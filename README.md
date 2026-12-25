# HireMe AI — Python Edition

![Python](https://img.shields.io/badge/Python-3.12-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688) ![Streamlit](https://img.shields.io/badge/Streamlit-frontend-FF4B4B)

**Live app:** https://hireme-ai-frontend.onrender.com (free hosting, so the first load after idle can take a minute)

A Python-only application project: Streamlit frontend + FastAPI backend + SQLite + SQLAlchemy + JWT + optional Groq AI.

## Features

- Job seeker and recruiter registration/login
- Browse and search jobs
- Recruiters can create job listings
- Job seekers can apply to jobs
- Recruiters can review applications and update statuses
- PDF resume upload and text extraction
- AI resume review, job-match analysis, and interview question generation
- Works without a Groq key for core recruitment features; AI features show a setup message or use a basic local fallback

## Requirements

- Python 3.12 recommended
- A Groq API key is optional and only needed for Groq-powered AI responses

## 1. Create and activate a virtual environment (Windows PowerShell)

From the project root:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 2. Configure environment

```powershell
Copy-Item .env.example .env
```

Open `.env` and set a long random `SECRET_KEY`. Add your `GROQ_API_KEY` if you want AI responses.

Never upload `.env` to GitHub.

## 3. Start the backend

Open terminal 1 in the project root:

```powershell
uvicorn backend.main:app --reload
```

Backend docs: http://127.0.0.1:8000/docs

Health check: http://127.0.0.1:8000/health

## 4. Start the Python frontend

Open terminal 2 in the project root and activate the same environment:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run frontend\app.py
```

Streamlit opens at http://localhost:8501.

## Suggested first test

1. Register a **Recruiter** account.
2. Open Recruiter Dashboard and publish a sample job.
3. Log out and register a **Job Seeker** account.
4. Browse jobs and apply.
5. Upload a PDF resume in AI Tools.
6. Try resume review, job matching, and interview questions.

## Project structure

```text
HireMeAI_Python/
├── backend/
│   ├── __init__.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── security.py
│   ├── ai_service.py
│   └── main.py
├── frontend/
│   └── app.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Important notes

- This is a learning/portfolio MVP, not a production hiring system.
- The local SQLite database is created automatically on first backend startup.
- Streamlit talks to FastAPI server-to-server, so the browser CORS issue from the previous HTML/JavaScript frontend is avoided.
- The frontend source is Python. Streamlit itself renders the interface in the browser, but you do not need to write JavaScript.
- Before public deployment, add email verification, password reset, upload scanning, rate limiting, stronger audit logging, database migrations, and production hosting configuration.
