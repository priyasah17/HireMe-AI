"""Live real-company jobs from public Greenhouse career boards.

Fetches real openings from companies' own Greenhouse boards, India + abroad/remote-global locations, caches in memory for an hour, and never raises: a board
that fails is simply skipped.
"""
import time
from concurrent.futures import ThreadPoolExecutor

import requests

# Greenhouse board token -> display company name (India openings verified)
BOARDS = {
    "groww": "Groww",
    "druva": "Druva",
    "airbnb": "Airbnb",
    "stripe": "Stripe",
    "databricks": "Databricks",
    "mongodb": "MongoDB",
    "elastic": "Elastic",
    "gitlab": "GitLab",
    "figma": "Figma",
    "twilio": "Twilio",
    "okta": "Okta",
    "coinbase": "Coinbase",
    "anthropic": "Anthropic",
    # Global / remote-first companies (abroad openings verified)
    "canonical": "Canonical",
    "mozilla": "Mozilla",
    "wikimedia": "Wikimedia Foundation",
    "cloudflare": "Cloudflare",
    "datadog": "Datadog",
    "dropbox": "Dropbox",
    "reddit": "Reddit",
    "asana": "Asana",
    "airtable": "Airtable",
}

API_URL = "https://boards-api.greenhouse.io/v1/boards/{token}/jobs"
CACHE_TTL_SECONDS = 60 * 60
MAX_PER_COMPANY = 15
MAX_ABROAD_PER_COMPANY = 10

# location keyword -> normalized city (checked in order)
CITY_KEYWORDS = [
    ("bengaluru", "Bengaluru"), ("bangalore", "Bengaluru"),
    ("pune", "Pune"),
    ("mumbai", "Mumbai"),
    ("hyderabad", "Hyderabad"),
    ("gurugram", "Gurugram"), ("gurgaon", "Gurugram"),
    ("noida", "Noida"),
    ("delhi", "Delhi"),
    ("chennai", "Chennai"),
    ("kolkata", "Kolkata"),
    ("ahmedabad", "Ahmedabad"),
    ("jaipur", "Jaipur"),
]

_cache = {"fetched_at": 0.0, "jobs": []}


def _normalize_city(location_name):
    """Return normalized city for an India location, or None if not India."""
    text = (location_name or "").strip().lower()
    if not text:
        return None
    for keyword, city in CITY_KEYWORDS:
        if keyword in text:
            return city
    if "india" in text:
        return "Remote" if "remote" in text else "India"
    if "remote" in text or "home based" in text or "distributed" in text or "worldwide" in text:
        return "Remote (Global)"
    return "Abroad"


def _fetch_board(token_company):
    token, company = token_company
    try:
        response = requests.get(API_URL.format(token=token), timeout=8)
        response.raise_for_status()
        raw_jobs = response.json().get("jobs", [])
    except Exception:
        return []
    jobs = []
    for raw in raw_jobs:
        location = (raw.get("location") or {}).get("name", "")
        city = _normalize_city(location)
        if not city:
            continue
        url = raw.get("absolute_url") or ""
        if not url.startswith("https://"):
            continue
        jobs.append({
            "title": (raw.get("title") or "").strip(),
            "company": company,
            "location": location.strip(),
            "city": city,
            "url": url,
            "updated_at": raw.get("updated_at") or "",
            "source": "Greenhouse",
        })
    jobs.sort(key=lambda j: j["updated_at"], reverse=True)
    india = [j for j in jobs if j["city"] not in ("Abroad", "Remote (Global)")]
    abroad = [j for j in jobs if j["city"] in ("Abroad", "Remote (Global)")]
    return india[:MAX_PER_COMPANY] + abroad[:MAX_ABROAD_PER_COMPANY]


def get_external_jobs(search="", city=""):
    """Return cached/filtered live jobs; empty list if all fetches fail."""
    now = time.time()
    if now - _cache["fetched_at"] > CACHE_TTL_SECONDS or not _cache["jobs"]:
        try:
            with ThreadPoolExecutor(max_workers=8) as pool:
                results = list(pool.map(_fetch_board, BOARDS.items()))
            jobs = [job for board_jobs in results for job in board_jobs]
            jobs.sort(key=lambda j: j["updated_at"], reverse=True)
            if jobs:  # keep stale cache rather than caching an outage
                _cache["jobs"] = jobs
                _cache["fetched_at"] = now
        except Exception:
            pass
    jobs = _cache["jobs"]
    if city and city != "All cities":
        c = city.strip().lower()
        if c == "abroad":
            jobs = [j for j in jobs if j["city"] in ("Abroad", "Remote (Global)")]
        else:
            jobs = [j for j in jobs if j["city"].lower() == c]
    if search and search.strip():
        term = search.strip().lower()
        jobs = [j for j in jobs
                if term in j["title"].lower() or term in j["company"].lower()
                or term in j["location"].lower() or term in j["city"].lower()]
    return jobs
