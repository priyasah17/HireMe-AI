"""Starter job listings across India's metro cities.

Seeded on startup when missing (checked by title+company), so the live
site gets them even if other jobs already exist, and restarts never
create duplicates.
"""
import secrets

SEED_JOBS = [
    # Bengaluru
    dict(title="Python Backend Developer", company="CloudNest Labs", location="Bengaluru", job_type="Full-time",
         description="Build REST APIs with FastAPI and PostgreSQL for a SaaS product. 1-3 years experience. Hybrid, 3 days in office.",
         skills="Python, FastAPI, PostgreSQL, Docker, REST APIs"),
    dict(title="Frontend Developer (React)", company="PixelKart", location="Bengaluru", job_type="Full-time",
         description="Build responsive e-commerce interfaces in React and TypeScript. 2+ years experience. Hybrid role.",
         skills="React, TypeScript, HTML, CSS, JavaScript"),
    dict(title="Machine Learning Engineer", company="DataSutra AI", location="Bengaluru", job_type="Full-time",
         description="Train and deploy ML models for recommendation systems. 2-4 years experience. Hybrid, flexible hours.",
         skills="Python, Machine Learning, PyTorch, SQL, MLOps"),
    dict(title="AI Intern", company="NeuralNest", location="Bengaluru", job_type="Internship",
         description="6-month internship working on LLM applications and prompt engineering. Freshers and final-year students welcome. Work from office.",
         skills="Python, LLMs, Prompt Engineering, Git"),
    # Pune
    dict(title="Full-Stack Developer", company="WebBridge Solutions", location="Pune", job_type="Full-time",
         description="Own features end to end with React and Node.js. 2-4 years experience. Hybrid, Hinjewadi office.",
         skills="React, Node.js, JavaScript, MongoDB, REST APIs"),
    dict(title="QA Automation Engineer", company="TestCraft Systems", location="Pune", job_type="Full-time",
         description="Write automated test suites with Selenium and Python. 1-3 years experience. Work from office.",
         skills="Selenium, Python, Pytest, API Testing, Jenkins"),
    dict(title="UI/UX Designer", company="StudioKala", location="Pune", job_type="Contract",
         description="Design mobile and web experiences in Figma for fintech clients. 2+ years experience, portfolio required. Hybrid.",
         skills="Figma, UI Design, UX Research, Prototyping"),
    # Mumbai
    dict(title="Data Analyst", company="FinEdge Analytics", location="Mumbai", job_type="Full-time",
         description="Analyse financial data and build dashboards for banking clients. 1-3 years experience. Hybrid, BKC office.",
         skills="SQL, Excel, Power BI, Python, Statistics"),
    dict(title="Java Developer", company="HarbourTech", location="Mumbai", job_type="Full-time",
         description="Develop microservices with Spring Boot for a payments platform. 3-5 years experience. Work from office.",
         skills="Java, Spring Boot, Microservices, MySQL, Kafka"),
    dict(title="Digital Marketing Executive", company="BrandWave Media", location="Mumbai", job_type="Full-time",
         description="Run SEO, social media and paid campaigns for D2C brands. 1-2 years experience. Hybrid.",
         skills="SEO, Google Ads, Social Media, Content Marketing, Analytics"),
    dict(title="Product Manager", company="Mumbai FinServe", location="Mumbai", job_type="Full-time",
         description="Own the roadmap for a retail lending product. 3+ years product experience, fintech preferred. Hybrid.",
         skills="Product Strategy, Roadmapping, SQL, User Research, Agile"),
    # Hyderabad
    dict(title="DevOps Engineer", company="CloudYatra", location="Hyderabad", job_type="Full-time",
         description="Manage AWS infrastructure, CI/CD pipelines and Kubernetes clusters. 2-4 years experience. Hybrid, HITEC City.",
         skills="AWS, Kubernetes, Docker, Terraform, CI/CD"),
    dict(title="Data Scientist", company="InsightGrid", location="Hyderabad", job_type="Full-time",
         description="Build predictive models and dashboards for healthcare data. 2+ years experience. Hybrid.",
         skills="Python, Pandas, Machine Learning, SQL, Tableau"),
    dict(title="Python Developer (Fresher)", company="CodeSahyadri", location="Hyderabad", job_type="Full-time",
         description="Entry-level role building web apps with Django. Freshers with strong Python basics welcome. Work from office.",
         skills="Python, Django, HTML, CSS, SQL"),
    dict(title="HR Executive", company="PeopleFirst Consulting", location="Hyderabad", job_type="Full-time",
         description="Handle end-to-end recruitment for IT roles. 1-3 years experience. Work from office.",
         skills="Recruitment, Screening, HR Operations, Communication"),
    # Gurugram
    dict(title="Full-Stack Developer (MERN)", company="Gurgaon Growth Labs", location="Gurugram", job_type="Full-time",
         description="Build growth products with MongoDB, Express, React and Node. 2-4 years experience. Hybrid, Cyber City.",
         skills="MongoDB, Express, React, Node.js, JavaScript"),
    dict(title="Business Analyst", company="NorthStar Consulting", location="Gurugram", job_type="Full-time",
         description="Gather requirements and analyse business processes for enterprise clients. 2+ years experience. Hybrid.",
         skills="Requirements Analysis, Excel, SQL, Stakeholder Management"),
    dict(title="Content Writer", company="StorySutra", location="Gurugram", job_type="Part-time",
         description="Write blogs and website copy for tech startups. 1+ years experience, strong English required. Remote-friendly, part-time.",
         skills="Content Writing, SEO, Editing, Research"),
    # Noida
    dict(title="Backend Developer (Node.js)", company="NoidaTech Park", location="Noida", job_type="Full-time",
         description="Build scalable APIs and services with Node.js and PostgreSQL. 1-3 years experience. Hybrid, Sector 62.",
         skills="Node.js, PostgreSQL, REST APIs, Redis, Docker"),
    dict(title="Android Developer", company="AppVriksh", location="Noida", job_type="Full-time",
         description="Develop Android apps in Kotlin for a logistics platform. 2+ years experience. Work from office.",
         skills="Kotlin, Android, Jetpack Compose, REST APIs"),
    dict(title="Technical Support Engineer", company="HelpDesk India", location="Noida", job_type="Full-time",
         description="Support SaaS customers over chat, email and calls. Freshers welcome, good communication skills. Rotational shifts, work from office.",
         skills="Customer Support, Troubleshooting, Communication, Ticketing Tools"),
    # Delhi
    dict(title="Frontend Developer (Vue.js)", company="Capital Web Works", location="Delhi", job_type="Full-time",
         description="Build dashboards and marketing sites with Vue.js. 1-3 years experience. Hybrid, Connaught Place.",
         skills="Vue.js, JavaScript, HTML, CSS, Tailwind"),
    dict(title="Sales Executive", company="Delhi Trade Links", location="Delhi", job_type="Full-time",
         description="B2B sales for software services across Delhi NCR. 1-2 years experience. Field + office role.",
         skills="B2B Sales, Negotiation, CRM, Communication"),
    dict(title="Data Entry Associate", company="InfoServe BPO", location="Delhi", job_type="Part-time",
         description="Accurate data entry and document processing. Freshers welcome. Part-time, work from office.",
         skills="MS Excel, Typing, Attention to Detail"),
    # Chennai
    dict(title="Software Engineer (Java)", company="MarinaSoft", location="Chennai", job_type="Full-time",
         description="Build enterprise applications with Java and Angular. 2-4 years experience. Hybrid, OMR office.",
         skills="Java, Angular, Spring, Oracle, REST APIs"),
    dict(title="Cloud Support Engineer", company="SouthCloud", location="Chennai", job_type="Full-time",
         description="Support customers on AWS and Azure workloads. 1-3 years experience. Hybrid.",
         skills="AWS, Azure, Linux, Networking, Troubleshooting"),
    dict(title="Graphic Designer", company="Chennai Creative Co", location="Chennai", job_type="Contract",
         description="Design social media creatives and brand assets. 1+ years experience, portfolio required. Hybrid.",
         skills="Photoshop, Illustrator, Canva, Branding"),
    # Kolkata
    dict(title="Web Developer (PHP/Laravel)", company="Hooghly Digital", location="Kolkata", job_type="Full-time",
         description="Build and maintain client websites with Laravel and MySQL. 1-3 years experience. Hybrid, Salt Lake.",
         skills="PHP, Laravel, MySQL, JavaScript, HTML, CSS"),
    dict(title="Accountant", company="Bengal Finance Group", location="Kolkata", job_type="Full-time",
         description="Manage GST, TDS and monthly books in Tally. 2+ years experience. Work from office.",
         skills="Tally, GST, Accounting, Excel"),
    # Ahmedabad
    dict(title="React Native Developer", company="Sabarmati Apps", location="Ahmedabad", job_type="Full-time",
         description="Build cross-platform mobile apps with React Native. 2+ years experience. Hybrid.",
         skills="React Native, JavaScript, TypeScript, REST APIs"),
    dict(title="SEO Specialist", company="Gujarat Growth Media", location="Ahmedabad", job_type="Full-time",
         description="Own organic growth for e-commerce clients. 1-3 years experience. Work from office.",
         skills="SEO, Google Analytics, Keyword Research, Link Building"),
    # Jaipur
    dict(title="Python Intern", company="PinkCity Tech", location="Jaipur", job_type="Internship",
         description="3-6 month internship on web scraping and automation projects. Students and freshers welcome. Work from office.",
         skills="Python, Web Scraping, APIs, Git"),
    dict(title="Customer Success Associate", company="Jaipur SaaS Co", location="Jaipur", job_type="Full-time",
         description="Onboard and support small-business customers. 0-2 years experience. Hybrid.",
         skills="Customer Success, Communication, CRM, Problem Solving"),
    # Remote
    dict(title="Remote Python Developer", company="WorkFromAnywhere Labs", location="Remote", job_type="Full-time",
         description="Fully remote role building data pipelines and APIs. 2-4 years experience. Async-first team across India.",
         skills="Python, FastAPI, Airflow, PostgreSQL, Docker"),
    dict(title="Remote UI Designer", company="Distributed Design Studio", location="Remote", job_type="Contract",
         description="Design product interfaces for global startups. 2+ years experience, portfolio required. Fully remote, contract.",
         skills="Figma, UI Design, Design Systems, Prototyping"),
    dict(title="Remote Content Marketer", company="RemoteReach", location="Remote", job_type="Part-time",
         description="Write and promote content for a B2B SaaS blog. 1+ years experience. Fully remote, part-time.",
         skills="Content Marketing, SEO, Writing, Social Media"),
]


def seed_missing_jobs(db) -> int:
    """Insert any seed jobs that don't exist yet. Returns count inserted."""
    from . import models
    from .security import hash_password

    existing = {(j.title, j.company) for j in db.query(models.Job.title, models.Job.company).all()}
    missing = [j for j in SEED_JOBS if (j["title"], j["company"]) not in existing]
    if not missing:
        return 0

    recruiter = db.query(models.User).filter_by(email="jobs@hireme.ai").first()
    if not recruiter:
        recruiter = models.User(
            full_name="HireMe Jobs",
            email="jobs@hireme.ai",
            password_hash=hash_password(secrets.token_urlsafe(32)),
            role="recruiter",
        )
        db.add(recruiter)
        db.commit()
        db.refresh(recruiter)

    for job in missing:
        db.add(models.Job(**job, recruiter_id=recruiter.id))
    db.commit()
    return len(missing)
