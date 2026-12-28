# Architecture

Streamlit frontend -> FastAPI backend -> SQLAlchemy database. JWT auth with job-seeker and recruiter roles. External jobs are fetched from public Greenhouse boards and filtered for India and abroad sections. AI resume review and matching use the Groq API.
