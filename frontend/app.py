import html
import os
from collections import Counter

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
API = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")

CITIES = ["Bengaluru", "Pune", "Mumbai", "Hyderabad", "Gurugram", "Noida",
          "Delhi", "Chennai", "Kolkata", "Ahmedabad", "Jaipur", "Remote"]
JOB_TYPES = ["Full-time", "Internship", "Part-time", "Contract"]

st.set_page_config(page_title="HireMe AI — Jobs across India", page_icon="💼",
                   layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: #f4f7fa; }
.block-container { padding-top: 1.4rem; max-width: 1150px; }
h1, h2, h3 { color: #0b2545; letter-spacing: -.02em; }

/* Sidebar */
section[data-testid="stSidebar"] { background: linear-gradient(180deg,#0b2545,#103a63); }
section[data-testid="stSidebar"] * { color: #eaf2f8 !important; }
section[data-testid="stSidebar"] .stRadio label { padding: .35rem .5rem; border-radius: 8px; }
section[data-testid="stSidebar"] button { background: rgba(255,255,255,.12); border: 1px solid rgba(255,255,255,.35); color: #fff; }
.brand { font-size: 1.55rem; font-weight: 800; color: #fff; }
.brand span { color: #2dd4bf; }
.brand-sub { color: #a9c6de; font-size: .85rem; margin-bottom: .6rem; }

/* Hero */
.hero { background: linear-gradient(120deg,#0b2545 0%,#0e4d64 55%,#0d9488 100%);
        padding: 2.6rem 2.2rem; border-radius: 24px; color: #fff; margin-bottom: 1.2rem;
        box-shadow: 0 14px 34px rgba(11,37,69,.25); }
section[data-testid="stMain"] .stMarkdown .hero h1, .hero h1 { color: #fff !important; font-size: 2.6rem; line-height: 1.12; margin: 0 0 .55rem 0; }
section[data-testid="stMain"] .stMarkdown .hero p, .hero p { color: #cdeee8 !important; font-size: 1.08rem; margin: 0; max-width: 640px; }
.hero .accent { color: #5eead4; }
.page-head { background: linear-gradient(120deg,#0b2545,#0d9488); padding: 1.5rem 1.8rem;
             border-radius: 20px; color: #fff; margin-bottom: 1.1rem; }
section[data-testid="stMain"] .stMarkdown .page-head h1, .page-head h1 { color: #fff !important; font-size: 1.9rem; margin: 0 0 .3rem 0; }
section[data-testid="stMain"] .stMarkdown .page-head p, .page-head p { color: #cdeee8 !important; margin: 0; }

/* Stat cards */
.stat { background: #fff; border-radius: 18px; padding: 1.15rem 1.25rem; text-align: center;
        box-shadow: 0 4px 18px rgba(11,37,69,.08); border: 1px solid #e3ecf3; }
.stat .num { font-size: 2rem; font-weight: 800; color: #0d9488; line-height: 1.1; }
.stat .lbl { color: #5b7186; font-size: .88rem; font-weight: 600; }

/* Job cards */
.job-card { background: #fff; border: 1px solid #e3ecf3; border-left: 5px solid #0d9488;
            border-radius: 16px; padding: 1.15rem 1.3rem; margin-bottom: .35rem;
            box-shadow: 0 4px 16px rgba(11,37,69,.07); }
.job-title { font-size: 1.18rem; font-weight: 700; color: #0b2545; }
.job-company { color: #0d9488; font-weight: 600; }
.job-desc { color: #43586c; font-size: .95rem; margin-top: .45rem; }
.badge { display: inline-block; padding: .16rem .65rem; border-radius: 999px;
         font-size: .78rem; font-weight: 700; margin-right: .4rem; }
.badge-city { background: #e0f2f1; color: #0f766e; }
.badge-type { background: #e3ecf8; color: #14406e; }
.chip { display: inline-block; background: #f0f5f9; color: #33526e; border: 1px solid #dce7f0;
        padding: .14rem .6rem; border-radius: 999px; font-size: .78rem; font-weight: 600;
        margin: .25rem .3rem 0 0; }

/* Info / status cards */
.info-card { background: #fff; border: 1px solid #e3ecf3; border-radius: 16px;
             padding: 1.15rem 1.3rem; box-shadow: 0 4px 16px rgba(11,37,69,.07); height: 100%; }
.info-card h3 { margin-top: 0; }
.muted { color: #5b7186; font-size: .92rem; }
.status { display: inline-block; padding: .16rem .7rem; border-radius: 999px; font-size: .8rem; font-weight: 700; }
.st-submitted { background: #e3ecf8; color: #14406e; }
.st-review { background: #fef3c7; color: #92400e; }
.st-good { background: #d1fae5; color: #065f46; }
.st-bad { background: #fee2e2; color: #991b1b; }

/* Buttons & inputs */
div.stButton > button, div.stFormSubmitButton > button { border-radius: 12px; font-weight: 700; }
div.stButton > button[kind="primary"], div.stFormSubmitButton > button[kind="primary"] {
    background: linear-gradient(120deg,#0d9488,#14b8a6); border: none; color: #fff;
    box-shadow: 0 6px 16px rgba(13,148,136,.35); }
div.stButton > button[kind="primary"]:hover, div.stFormSubmitButton > button[kind="primary"]:hover {
    background: linear-gradient(120deg,#0f766e,#0d9488); color: #fff; }
.stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {
    border-radius: 12px !important; background: #ffffff !important; color: #0b2545 !important;
    border: 1.5px solid #b9cddd !important; }
.stTextInput input::placeholder, .stTextArea textarea::placeholder { color: #7d93a8 !important; opacity: 1; }
.stSelectbox div[data-baseweb="select"] * { color: #0b2545 !important; }
div[data-baseweb="popover"] li, div[data-baseweb="menu"] li { color: #0b2545 !important; background: #ffffff !important; }
div[data-baseweb="popover"] li:hover, div[data-baseweb="menu"] li:hover { background: #e6f4f1 !important; }
/* Labels, tabs, captions in main area: always dark on light (fixes white-on-white in dark mode) */
section[data-testid="stMain"] label, section[data-testid="stMain"] .stMarkdown p,
section[data-testid="stMain"] [data-testid="stCaptionContainer"],
section[data-testid="stMain"] button[data-baseweb="tab"] { color: #1c3a57 !important; }
section[data-testid="stMain"] .stRadio label, section[data-testid="stMain"] .stCheckbox label { color: #1c3a57 !important; }
div[data-testid="stFileUploader"] section { background: #ffffff !important; color: #0b2545 !important; }
div[data-testid="stFileUploader"] * { color: #0b2545 !important; }
div[data-testid="stMetric"] { background: #fff; border: 1px solid #e3ecf3; border-radius: 16px;
    padding: 1rem 1.2rem; box-shadow: 0 4px 16px rgba(11,37,69,.07); }

@media (max-width: 640px) {
    .hero { padding: 1.6rem 1.2rem; }
    .hero h1 { font-size: 1.75rem; }
    .page-head h1 { font-size: 1.45rem; }
    .stat .num { font-size: 1.5rem; }
}
</style>
""", unsafe_allow_html=True)

for key, default in [("token", ""), ("user", None), ("page", "Home"),
                     ("search_term", ""), ("city_filter", "All cities"),
                     ("type_filter", "All types")]:
    if key not in st.session_state:
        st.session_state[key] = default


def api(method, path, **kwargs):
    headers = kwargs.pop("headers", {})
    if st.session_state.token:
        headers["Authorization"] = f"Bearer {st.session_state.token}"
    try:
        response = requests.request(method, f"{API}{path}", headers=headers, timeout=60, **kwargs)
        if response.status_code >= 400:
            try:
                detail = response.json().get("detail", response.text)
            except Exception:
                detail = response.text
            st.error(str(detail))
            return None
        if response.status_code == 204:
            return {}
        return response.json()
    except requests.RequestException:
        st.warning("⏳ The server is waking up — free hosting sleeps when idle. "
                   "Please wait a few seconds and try again.")
        return None


def login_success(data):
    st.session_state.token = data["access_token"]
    st.session_state.user = data["user"]
    st.session_state.page = "My Dashboard"
    st.success("Welcome! You are logged in.")
    st.rerun()


def go_to_jobs(city=None, term=None):
    if city:
        st.session_state.city_filter = city
    if term is not None:
        st.session_state.search_term = term
    st.session_state.page = "Explore Jobs"
    st.rerun()


def esc(value):
    return html.escape(str(value or ""))


def job_card(job, show_apply=True):
    skills = [s.strip() for s in (job.get("skills") or "").split(",") if s.strip()]
    chips = "".join(f'<span class="chip">{esc(s)}</span>' for s in skills)
    st.markdown(f"""
    <div class="job-card">
      <div class="job-title">{esc(job['title'])}</div>
      <div class="job-company">{esc(job['company'])}</div>
      <div style="margin-top:.5rem">
        <span class="badge badge-city">📍 {esc(job['location'])}</span>
        <span class="badge badge-type">{esc(job['job_type'])}</span>
      </div>
      <div class="job-desc">{esc(job['description'])}</div>
      <div>{chips}</div>
    </div>
    """, unsafe_allow_html=True)
    if show_apply:
        user = st.session_state.user
        if user and user["role"] == "job_seeker":
            if st.button("Apply now", key=f"apply_{job['id']}", type="primary"):
                with st.spinner("Submitting your application…"):
                    result = api("POST", f"/api/jobs/{job['id']}/apply")
                if result:
                    st.success("✅ " + result.get("message", "Application submitted!"))
        elif user:
            st.caption("Recruiter account — applying is for job seekers.")
        else:
            if st.button("Log in to apply", key=f"login_apply_{job['id']}"):
                st.session_state.page = "Login / Register"
                st.rerun()
    st.write("")


def status_badge(status):
    s = (status or "Submitted").strip()
    cls = {"Submitted": "st-submitted", "Under Review": "st-review",
           "Shortlisted": "st-good", "Hired": "st-good", "Rejected": "st-bad"}.get(s, "st-submitted")
    return f'<span class="status {cls}">{esc(s)}</span>'


# ---------------- Sidebar ----------------
with st.sidebar:
    st.markdown('<div class="brand">💼 HireMe <span>AI</span></div>'
                '<div class="brand-sub">Jobs across India’s metro cities</div>',
                unsafe_allow_html=True)
    if st.session_state.user:
        st.success(f"Signed in as {st.session_state.user['full_name']}")
        st.caption(st.session_state.user["role"].replace("_", " ").title())
        nav = ["Home", "Explore Jobs", "Real Company Jobs", "My Dashboard", "AI Career Tools"]
    else:
        nav = ["Home", "Explore Jobs", "Real Company Jobs", "Login / Register"]
    selected = st.radio("Navigation", nav,
                        index=nav.index(st.session_state.page) if st.session_state.page in nav else 0)
    st.session_state.page = selected
    if st.session_state.user and st.button("Log out", use_container_width=True):
        st.session_state.token = ""
        st.session_state.user = None
        st.session_state.page = "Home"
        st.rerun()
    st.divider()
    st.caption("Bengaluru · Pune · Mumbai · Hyderabad · Gurugram · Noida · Delhi · Chennai · Kolkata · Ahmedabad · Jaipur · Remote")

page = st.session_state.page
user = st.session_state.user

# ---------------- Home ----------------
if page == "Home":
    st.markdown("""
    <div class="hero">
      <h1>Find your next job in <span class="accent">India’s metro cities</span></h1>
      <p>Real openings across Bengaluru, Pune, Mumbai, Hyderabad, Gurugram, Noida and more —
         with AI help to polish your resume and prepare for interviews.</p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("hero_search"):
        c1, c2 = st.columns([4, 1])
        with c1:
            term = st.text_input("Search jobs", placeholder="Role, skill or company — e.g. Python Developer",
                                 label_visibility="collapsed")
        with c2:
            searched = st.form_submit_button("🔍 Search", type="primary", use_container_width=True)
    if searched:
        go_to_jobs(term=term)

    jobs = api("GET", "/api/jobs") or []
    cities_covered = len({j["location"] for j in jobs}) if jobs else 0
    companies = len({j["company"] for j in jobs}) if jobs else 0
    s1, s2, s3 = st.columns(3)
    for col, num, lbl in [(s1, len(jobs), "Open jobs"), (s2, cities_covered, "Cities covered"),
                          (s3, companies, "Companies hiring")]:
        col.markdown(f'<div class="stat"><div class="num">{num}</div><div class="lbl">{lbl}</div></div>',
                     unsafe_allow_html=True)
    st.write("")

    st.subheader("📍 Browse jobs by city")
    counts = Counter(j["location"] for j in jobs)
    cols = st.columns(4)
    for i, city in enumerate(CITIES):
        label = f"{city} ({counts.get(city, 0)})" if jobs else city
        if cols[i % 4].button(label, key=f"city_{city}", use_container_width=True):
            go_to_jobs(city=city)

    st.subheader("⭐ Latest jobs")
    if jobs:
        for job in jobs[:6]:
            job_card(job)
        if st.button("View all jobs →", type="primary"):
            go_to_jobs(city="All cities", term="")
    else:
        st.info("Jobs are loading — if this stays empty, the server may be waking up. Refresh in a moment.")


    st.subheader("🌐 Real company jobs")
    st.markdown('<div class="info-card"><h3>Live openings from real companies</h3>'
                '<p class="muted">Current roles at Groww, Stripe, Databricks, MongoDB, Airbnb, '
                'Anthropic &amp; more — fetched live from their career pages. '
                'Apply directly on the company site.</p></div>', unsafe_allow_html=True)
    st.write("")
    if st.button("Browse real company jobs →", type="primary"):
        st.session_state.page = "Real Company Jobs"
        st.rerun()
    st.write("")

    st.subheader("How HireMe AI works")
    a, b, c = st.columns(3)
    a.markdown('<div class="info-card"><h3>🔎 Discover</h3><p class="muted">Search roles by city, skill and job type across every metro city.</p></div>', unsafe_allow_html=True)
    b.markdown('<div class="info-card"><h3>📄 Improve</h3><p class="muted">Upload your PDF resume and get AI feedback and job-match scores.</p></div>', unsafe_allow_html=True)
    c.markdown('<div class="info-card"><h3>🎯 Prepare</h3><p class="muted">Generate interview questions for your target role and practise with confidence.</p></div>', unsafe_allow_html=True)
    st.write("")
    if not user and st.button("Create a free account", type="primary"):
        st.session_state.page = "Login / Register"
        st.rerun()

# ---------------- Login / Register ----------------
elif page == "Login / Register":
    st.markdown('<div class="page-head"><h1>Welcome to HireMe AI</h1>'
                '<p>Create an account or sign in to continue your career journey.</p></div>',
                unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["Create account", "Log in"])
    with tab1:
        with st.form("register_form"):
            full_name = st.text_input("Full name")
            email = st.text_input("Email address")
            password = st.text_input("Password (at least 8 characters)", type="password")
            role_label = st.selectbox("I am a", ["Job seeker", "Recruiter"])
            submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)
        if submitted:
            if not full_name.strip() or not email.strip() or len(password) < 8:
                st.warning("Enter your name, a valid email, and a password with at least 8 characters.")
            else:
                with st.spinner("Creating your account…"):
                    data = api("POST", "/api/auth/register",
                               json={"full_name": full_name, "email": email, "password": password,
                                     "role": "job_seeker" if role_label == "Job seeker" else "recruiter"})
                if data:
                    login_success(data)
    with tab2:
        with st.form("login_form"):
            email = st.text_input("Email", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")
            submitted = st.form_submit_button("Log in", type="primary", use_container_width=True)
        if submitted:
            with st.spinner("Logging you in…"):
                data = api("POST", "/api/auth/login", json={"email": email, "password": password})
            if data:
                login_success(data)

# ---------------- Explore Jobs ----------------
elif page == "Explore Jobs":
    st.markdown('<div class="page-head"><h1>Explore jobs</h1>'
                '<p>Openings across Bengaluru, Pune, Mumbai, Hyderabad, Gurugram, Noida and every metro city.</p></div>',
                unsafe_allow_html=True)
    c1, c2, c3 = st.columns([2, 1, 1])
    with c1:
        term = st.text_input("Job title, skill, or company",
                             value=st.session_state.search_term, placeholder="Python Developer")
    with c2:
        city_options = ["All cities"] + CITIES
        city = st.selectbox("City", city_options,
                            index=city_options.index(st.session_state.city_filter)
                            if st.session_state.city_filter in city_options else 0)
    with c3:
        type_options = ["All types"] + JOB_TYPES
        jtype = st.selectbox("Job type", type_options,
                             index=type_options.index(st.session_state.type_filter)
                             if st.session_state.type_filter in type_options else 0)
    st.session_state.search_term = term
    st.session_state.city_filter = city
    st.session_state.type_filter = jtype

    with st.spinner("Loading jobs…"):
        jobs = api("GET", "/api/jobs",
                   params={"search": term, "location": "" if city == "All cities" else city})
    if jobs is not None:
        if jtype != "All types":
            jobs = [j for j in jobs if j["job_type"] == jtype]
        if not jobs:
            st.info("😕 No jobs match your search yet. Try another city or clear the filters — "
                    "new roles are added regularly.")
            if st.button("Clear filters"):
                st.session_state.search_term = ""
                st.session_state.city_filter = "All cities"
                st.session_state.type_filter = "All types"
                st.rerun()
        else:
            where = city if city != "All cities" else "all cities"
            st.markdown(f"**{len(jobs)} job{'s' if len(jobs) != 1 else ''}** in {where}")
            for job in jobs:
                job_card(job)

# ---------------- Real Company Jobs ----------------
elif page == "Real Company Jobs":
    st.markdown('<div class="page-head"><h1>Real jobs from real companies</h1>'
                '<p>Live openings from company career pages — Apply opens the company’s own site.</p></div>',
                unsafe_allow_html=True)
    st.caption("These are actual current openings at companies like Groww, Stripe, Databricks, "
               "MongoDB, Airbnb and Anthropic, updated from their career pages. "
               "Clicking Apply takes you to the company’s application page.")
    c1, c2 = st.columns([2, 1])
    with c1:
        ext_term = st.text_input("Job title or company", placeholder="e.g. Python, Groww, Stripe",
                                 key="ext_search")
    with c2:
        ext_city_options = ["All cities"] + CITIES + ["India"]
        ext_city = st.selectbox("City", ext_city_options, key="ext_city")
    with st.spinner("Fetching live openings…"):
        data = api("GET", "/api/external-jobs",
                   params={"search": ext_term,
                           "city": "" if ext_city == "All cities" else ext_city})
    if data is not None:
        ext_jobs = data.get("jobs", [])
        if not ext_jobs:
            st.info("😕 No live openings match right now. Try another city or clear the search — "
                    "new roles appear as companies post them.")
        else:
            where = ext_city if ext_city != "All cities" else "all cities"
            st.markdown(f"**{len(ext_jobs)} live opening{'s' if len(ext_jobs) != 1 else ''}** in {where}")
            for job in ext_jobs:
                updated = str(job.get("updated_at") or "")[:10]
                date_badge = f'<span class="badge badge-type">🗓 Updated {esc(updated)}</span>' if updated else ""
                st.markdown(f"""
                <div class="job-card">
                  <div class="job-title">{esc(job['title'])}</div>
                  <div class="job-company">{esc(job['company'])}</div>
                  <div style="margin-top:.5rem">
                    <span class="badge badge-city">📍 {esc(job['city'])}</span>
                    <span class="badge badge-type">{esc(job['location'])}</span>
                    {date_badge}
                  </div>
                </div>
                """, unsafe_allow_html=True)
                st.link_button("Apply on company site ↗", job["url"], type="primary")
                st.write("")

# ---------------- Dashboard ----------------
elif page == "My Dashboard":
    if not user:
        st.warning("Please log in first.")
    elif user["role"] == "job_seeker":
        st.markdown(f'<div class="page-head"><h1>Hello, {esc(user["full_name"].split()[0])} 👋</h1>'
                    '<p>Your job search at a glance.</p></div>', unsafe_allow_html=True)
        applications = api("GET", "/api/applications/mine")
        if applications is not None:
            st.metric("Applications submitted", len(applications))
            st.write("")
            if applications:
                for item in applications:
                    st.markdown(f"""
                    <div class="job-card">
                      <div class="job-title">{esc(item['job']['title'])}</div>
                      <div class="job-company">{esc(item['job']['company'])}</div>
                      <div style="margin-top:.5rem">
                        <span class="badge badge-city">📍 {esc(item['job']['location'])}</span>
                        {status_badge(item['status'])}
                      </div>
                      <div class="muted" style="margin-top:.4rem">Applied: {esc(str(item['created_at'])[:10])}</div>
                    </div>""", unsafe_allow_html=True)
                    st.write("")
            else:
                st.info("You haven't applied to any jobs yet.")
                if st.button("Explore jobs →", type="primary"):
                    go_to_jobs(city="All cities", term="")
    else:
        st.markdown(f'<div class="page-head"><h1>Recruiter Dashboard</h1>'
                    f'<p>Welcome, {esc(user["full_name"])}. Publish jobs and manage applicants.</p></div>',
                    unsafe_allow_html=True)
        with st.expander("➕ Publish a new job", expanded=True):
            with st.form("create_job_form"):
                title = st.text_input("Job title", placeholder="Python Developer")
                company = st.text_input("Company name")
                c1, c2 = st.columns(2)
                with c1:
                    location = st.selectbox("City", CITIES)
                with c2:
                    job_type = st.selectbox("Job type", JOB_TYPES)
                skills = st.text_input("Required skills", placeholder="Python, FastAPI, SQL")
                description = st.text_area("Job description", height=130,
                                           placeholder="Experience level, work mode, responsibilities…")
                submit = st.form_submit_button("Publish job", type="primary")
            if submit:
                if not title.strip() or not company.strip() or len(description.strip()) < 10:
                    st.warning("Add a title, company and a description of at least 10 characters.")
                else:
                    payload = {"title": title, "company": company, "location": location,
                               "job_type": job_type, "skills": skills, "description": description}
                    with st.spinner("Publishing your job…"):
                        result = api("POST", "/api/jobs", json=payload)
                    if result:
                        st.success("✅ Your job has been published and is now live on Explore Jobs.")
        st.subheader("Applications received")
        rows = api("GET", "/api/recruiter/applications")
        if rows is not None:
            if not rows:
                st.info("No applications received yet. Jobs you publish will collect applications here.")
            else:
                for row in rows:
                    st.markdown(f"""
                    <div class="job-card">
                      <div class="job-title">{esc(row['applicant']['full_name'])}</div>
                      <div class="muted">{esc(row['applicant']['email'])}</div>
                      <div style="margin-top:.4rem">Applied for <b>{esc(row['job']['title'])}</b>
                      at {esc(row['job']['company'])} &nbsp;{status_badge(row['status'])}</div>
                    </div>""", unsafe_allow_html=True)
                    options = ["Submitted", "Under Review", "Shortlisted", "Rejected", "Hired"]
                    current = row["status"] if row["status"] in options else "Submitted"
                    c1, c2 = st.columns([2, 1])
                    with c1:
                        new_status = st.selectbox("Application status", options,
                                                  index=options.index(current),
                                                  key=f"status_{row['id']}",
                                                  label_visibility="collapsed")
                    with c2:
                        if st.button("Update status", key=f"update_{row['id']}", type="primary"):
                            with st.spinner("Updating…"):
                                result = api("PATCH", f"/api/recruiter/applications/{row['id']}",
                                             json={"status": new_status})
                            if result:
                                st.success("Status updated.")
                                st.rerun()
                    st.write("")

# ---------------- AI Career Tools ----------------
elif page == "AI Career Tools":
    st.markdown('<div class="page-head"><h1>AI Career Tools</h1>'
                '<p>Resume review, job matching and interview practice.</p></div>',
                unsafe_allow_html=True)
    if not user:
        st.warning("Please log in to use AI Career Tools.")
    elif user["role"] != "job_seeker":
        st.info("AI resume tools are available to job seeker accounts.")
    else:
        uploaded = st.file_uploader("Upload your resume (PDF, max 5 MB)", type=["pdf"])
        if uploaded and st.button("Upload resume", type="primary"):
            with st.spinner("Uploading and reading your resume…"):
                result = api("POST", "/api/resume/upload",
                             files={"file": (uploaded.name, uploaded.getvalue(), "application/pdf")})
            if result:
                st.success(f"✅ Uploaded {result['filename']} — resume text extracted.")
        t1, t2, t3 = st.tabs(["📄 Resume review", "🎯 Job match", "🎤 Interview practice"])
        with t1:
            st.write("Get strengths, improvement suggestions, and resume wording feedback.")
            if st.button("Review my resume", type="primary"):
                with st.spinner("Reviewing your resume…"):
                    result = api("POST", "/api/ai/resume-review")
                if result:
                    st.markdown(result["review"])
        with t2:
            jobs = api("GET", "/api/jobs")
            if jobs:
                choice = st.selectbox("Choose a job", jobs,
                                      format_func=lambda j: f"{j['title']} — {j['company']} ({j['location']})")
                if st.button("Compare resume with job", type="primary"):
                    with st.spinner("Comparing resume and job…"):
                        result = api("POST", f"/api/ai/match/{choice['id']}")
                    if result:
                        st.markdown(result["analysis"])
            else:
                st.info("No jobs are available to compare yet.")
        with t3:
            role = st.text_input("Target role", placeholder="Backend Developer / AI Intern")
            if st.button("Generate interview questions", type="primary"):
                if not role.strip():
                    st.warning("Enter a target role first.")
                else:
                    with st.spinner("Preparing interview questions…"):
                        result = api("POST", "/api/ai/interview", params={"role": role})
                    if result:
                        st.markdown(result["questions"])

st.divider()
st.caption("HireMe AI · Jobs across India’s metro cities · Streamlit frontend · FastAPI backend")
