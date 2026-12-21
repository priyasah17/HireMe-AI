import os
import requests
import streamlit as st
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
API = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(page_title="HireMe AI", page_icon="💼", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #f6f7fb; }
.block-container { padding-top: 1.8rem; max-width: 1180px; }
.hero { background: linear-gradient(120deg,#21134f,#5b35a8 65%,#8b5cf6); padding: 2.2rem; border-radius: 22px; color: white; margin-bottom: 1.2rem; }
.hero h1 { color: white; font-size: 2.55rem; margin-bottom: .4rem; }
.hero p { color: #e9ddff; font-size: 1.05rem; }
.panel { background: white; padding: 1.2rem; border: 1px solid #e8e9f0; border-radius: 16px; }
.small-muted { color: #73758a; font-size: .9rem; }
.job-card { background: white; border: 1px solid #e7e8f0; padding: 1.1rem; border-radius: 15px; margin-bottom: .8rem; }
div.stButton > button { border-radius: 10px; font-weight: 600; }
</style>
""", unsafe_allow_html=True)

if "token" not in st.session_state:
    st.session_state.token = ""
if "user" not in st.session_state:
    st.session_state.user = None
if "page" not in st.session_state:
    st.session_state.page = "Home"

def api(method, path, **kwargs):
    headers = kwargs.pop("headers", {})
    if st.session_state.token:
        headers["Authorization"] = f"Bearer {st.session_state.token}"
    try:
        response = requests.request(method, f"{API}{path}", headers=headers, timeout=30, **kwargs)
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
        st.error(f"Cannot connect to the backend at {API}. Start FastAPI in another terminal.")
        return None

def login_success(data):
    st.session_state.token = data["access_token"]
    st.session_state.user = data["user"]
    st.success("Welcome! You are logged in.")
    st.rerun()

with st.sidebar:
    st.markdown("## 💼 HireMe AI")
    st.caption("AI-powered career platform")
    if st.session_state.user:
        st.success(f"Signed in as {st.session_state.user['full_name']}")
        st.caption(st.session_state.user["role"].replace("_", " ").title())
        nav = ["Home", "Explore Jobs", "My Dashboard", "AI Career Tools"]
        selected = st.radio("Navigation", nav, index=nav.index(st.session_state.page) if st.session_state.page in nav else 0)
        st.session_state.page = selected
        if st.button("Log out", use_container_width=True):
            st.session_state.token = ""; st.session_state.user = None; st.session_state.page = "Home"; st.rerun()
    else:
        nav = ["Home", "Explore Jobs", "Login / Register"]
        selected = st.radio("Navigation", nav, index=nav.index(st.session_state.page) if st.session_state.page in nav else 0)
        st.session_state.page = selected
    st.divider()
    st.caption("Built with Python · Streamlit · FastAPI")

page = st.session_state.page
user = st.session_state.user

if page == "Home":
    st.markdown("""
    <div class="hero">
      <h1>Find work that moves you forward.</h1>
      <p>Discover opportunities, strengthen your resume, and prepare for interviews with HireMe AI.</p>
    </div>
    """, unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("Job discovery", "Explore", "Search opportunities")
    c2.metric("Resume support", "AI tools", "Get practical feedback")
    c3.metric("Career preparation", "Interview", "Practice with confidence")
    st.subheader("Explore opportunities")
    search = st.text_input("Search by role, skill, or company", placeholder="e.g. Python Developer, FastAPI, AI Intern")
    if st.button("Search jobs", type="primary"):
        st.session_state.search_term = search
        st.session_state.page = "Explore Jobs"
        st.rerun()
    st.subheader("How HireMe AI works")
    a, b, c = st.columns(3)
    a.markdown("### 🔎 Discover\nSearch roles that match your interests.")
    b.markdown("### 📄 Improve\nUpload a PDF resume and get feedback.")
    c.markdown("### 🎯 Prepare\nGenerate role-based interview practice.")
    if not user and st.button("Create a free account", type="primary"):
        st.session_state.page = "Login / Register"; st.rerun()

elif page == "Login / Register":
    st.markdown('<div class="hero"><h1>Welcome to HireMe AI</h1><p>Create an account or sign in to continue your career journey.</p></div>', unsafe_allow_html=True)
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
                data = api("POST", "/api/auth/register", json={"full_name": full_name, "email": email, "password": password, "role": "job_seeker" if role_label == "Job seeker" else "recruiter"})
                if data: login_success(data)
    with tab2:
        with st.form("login_form"):
            email = st.text_input("Email", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")
            submitted = st.form_submit_button("Log in", type="primary", use_container_width=True)
        if submitted:
            data = api("POST", "/api/auth/login", json={"email": email, "password": password})
            if data: login_success(data)

elif page == "Explore Jobs":
    st.markdown("## Explore opportunities")
    st.caption("Search roles and take the next step in your career.")
    c1, c2 = st.columns([2,1])
    with c1:
        term = st.text_input("Job title, skill, or company", value=st.session_state.get("search_term", ""), placeholder="Python Developer")
    with c2:
        location = st.text_input("Location", placeholder="Remote, Bengaluru, India")
    jobs = api("GET", "/api/jobs", params={"search": term, "location": location})
    if jobs is not None:
        if not jobs:
            st.info("No jobs found yet. If you are a recruiter, sign in and publish the first job from your dashboard.")
        else:
            st.caption(f"{len(jobs)} opportunity/opportunities found")
            for job in jobs:
                with st.container(border=True):
                    left, right = st.columns([4,1])
                    with left:
                        st.subheader(job["title"])
                        st.write(f"**{job['company']}** · {job['location']} · {job['job_type']}")
                        st.write(job["description"])
                        if job.get("skills"): st.caption("Skills: " + job["skills"])
                    with right:
                        st.write("")
                        if user and user["role"] == "job_seeker":
                            if st.button("Apply", key=f"apply_{job['id']}", type="primary"):
                                result = api("POST", f"/api/jobs/{job['id']}/apply")
                                if result: st.success(result["message"])
                        elif not user:
                            st.caption("Log in as a job seeker to apply.")

elif page == "My Dashboard":
    if not user:
        st.warning("Please log in first.")
    elif user["role"] == "job_seeker":
        st.markdown(f"## Hello, {user['full_name'].split()[0]} 👋")
        st.caption("Your job search at a glance.")
        applications = api("GET", "/api/applications/mine")
        if applications is not None:
            st.metric("Applications submitted", len(applications))
            if applications:
                for item in applications:
                    with st.container(border=True):
                        st.write(f"**{item['job']['title']}** — {item['job']['company']}")
                        st.caption(f"Status: {item['status']} · Applied: {str(item['created_at'])[:10]}")
            else:
                st.info("You haven't applied to any jobs yet. Explore opportunities to get started.")
    else:
        st.markdown(f"## Recruiter Dashboard")
        st.caption(f"Welcome, {user['full_name']}. Manage your job posts and applicants.")
        with st.expander("➕ Publish a new job", expanded=True):
            with st.form("create_job_form"):
                title = st.text_input("Job title", placeholder="Python Developer Intern")
                company = st.text_input("Company name")
                location = st.text_input("Location", value="Remote")
                job_type = st.selectbox("Job type", ["Full-time", "Internship", "Part-time", "Contract"])
                skills = st.text_input("Required skills", placeholder="Python, FastAPI, SQL")
                description = st.text_area("Job description", height=130)
                submit = st.form_submit_button("Publish job", type="primary")
            if submit:
                payload = {"title": title, "company": company, "location": location, "job_type": job_type, "skills": skills, "description": description}
                result = api("POST", "/api/jobs", json=payload)
                if result: st.success("Your job has been published.")
        st.subheader("Applications received")
        rows = api("GET", "/api/recruiter/applications")
        if rows is not None:
            if not rows:
                st.info("No applications received yet.")
            else:
                for row in rows:
                    with st.container(border=True):
                        st.write(f"**{row['applicant']['full_name']}** · {row['applicant']['email']}")
                        st.write(f"Applied for: {row['job']['title']} at {row['job']['company']}")
                        options = ["Submitted", "Under Review", "Shortlisted", "Rejected", "Hired"]
                        current = row["status"] if row["status"] in options else "Submitted"
                        new_status = st.selectbox("Application status", options, index=options.index(current), key=f"status_{row['id']}")
                        if st.button("Update status", key=f"update_{row['id']}"):
                            result = api("PATCH", f"/api/recruiter/applications/{row['id']}", json={"status": new_status})
                            if result: st.success("Status updated.")

elif page == "AI Career Tools":
    if not user:
        st.warning("Please log in to use AI Career Tools.")
    elif user["role"] != "job_seeker":
        st.info("AI resume tools are available to job seeker accounts.")
    else:
        st.markdown("## AI Career Tools")
        st.caption("Upload a PDF resume to get started.")
        uploaded = st.file_uploader("Upload your resume (PDF, max 5 MB)", type=["pdf"])
        if uploaded and st.button("Upload resume", type="primary"):
            result = api("POST", "/api/resume/upload", files={"file": (uploaded.name, uploaded.getvalue(), "application/pdf")})
            if result: st.success(f"Uploaded {result['filename']} and extracted resume text.")
        t1, t2, t3 = st.tabs(["Resume review", "Job match", "Interview practice"])
        with t1:
            st.write("Get strengths, improvement suggestions, and resume wording feedback.")
            if st.button("Review my resume"):
                with st.spinner("Reviewing your resume..."):
                    result = api("POST", "/api/ai/resume-review")
                if result: st.markdown(result["review"])
        with t2:
            jobs = api("GET", "/api/jobs")
            if jobs:
                choice = st.selectbox("Choose a job", jobs, format_func=lambda j: f"{j['title']} — {j['company']}")
                if st.button("Compare resume with job"):
                    with st.spinner("Comparing resume and job..."):
                        result = api("POST", f"/api/ai/match/{choice['id']}")
                    if result: st.markdown(result["analysis"])
            else:
                st.info("No jobs are available to compare yet.")
        with t3:
            role = st.text_input("Target role", placeholder="Backend Developer / AI Intern")
            if st.button("Generate interview questions"):
                if not role.strip():
                    st.warning("Enter a target role first.")
                else:
                    with st.spinner("Preparing interview questions..."):
                        result = api("POST", "/api/ai/interview", params={"role": role})
                    if result: st.markdown(result["questions"])

st.divider()
st.caption("HireMe AI · Python frontend powered by Streamlit · FastAPI backend")
