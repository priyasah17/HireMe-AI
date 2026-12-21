import os
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Header
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_
from dotenv import load_dotenv
from pypdf import PdfReader
from io import BytesIO

load_dotenv()

from .database import Base, engine, get_db, SessionLocal
from . import models, schemas
from .security import hash_password, verify_password, create_access_token, decode_token
from .ai_service import ask_groq
from .seed_jobs import seed_missing_jobs
from .external_jobs import get_external_jobs

Base.metadata.create_all(bind=engine)

# Seed starter metro-city jobs (idempotent: only inserts missing ones)
try:
    _db = SessionLocal()
    seed_missing_jobs(_db)
    _db.close()
except Exception:
    pass

app = FastAPI(title="HireMe AI API", description="Python-powered recruitment platform", version="1.0.0")

@app.get("/")
def root():
    return {"message": "Welcome to HireMe AI", "docs": "/docs", "health": "/health"}

@app.get("/health")
def health():
    return {"status": "healthy", "application": "HireMe AI"}

def current_user(authorization: Optional[str] = Header(default=None), db: Session = Depends(get_db)):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Please log in.")
    user_id = decode_token(authorization.split(" ", 1)[1])
    if not user_id:
        raise HTTPException(status_code=401, detail="Session expired. Please log in again.")
    user = db.get(models.User, user_id)
    if not user:
        raise HTTPException(status_code=401, detail="Account not found.")
    return user

def recruiter_only(user=Depends(current_user)):
    if user.role != "recruiter":
        raise HTTPException(status_code=403, detail="Recruiter account required.")
    return user

@app.post("/api/auth/register", response_model=schemas.TokenOut)
def register(data: schemas.RegisterIn, db: Session = Depends(get_db)):
    if data.role not in ("job_seeker", "recruiter"):
        raise HTTPException(status_code=400, detail="Choose Job Seeker or Recruiter.")
    if db.query(models.User).filter(models.User.email == data.email.lower()).first():
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    user = models.User(full_name=data.full_name.strip(), email=data.email.lower(), password_hash=hash_password(data.password), role=data.role)
    db.add(user); db.commit(); db.refresh(user)
    return {"access_token": create_access_token(user.id), "user": user}

@app.post("/api/auth/login", response_model=schemas.TokenOut)
def login(data: schemas.LoginIn, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == data.email.lower()).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password.")
    return {"access_token": create_access_token(user.id), "user": user}

@app.get("/api/auth/me", response_model=schemas.UserOut)
def me(user=Depends(current_user)):
    return user

@app.get("/api/jobs", response_model=list[schemas.JobOut])
def list_jobs(search: str = "", location: str = "", db: Session = Depends(get_db)):
    query = db.query(models.Job)
    if search.strip():
        term = f"%{search.strip()}%"
        query = query.filter(or_(models.Job.title.ilike(term), models.Job.company.ilike(term), models.Job.skills.ilike(term), models.Job.description.ilike(term)))
    if location.strip():
        query = query.filter(models.Job.location.ilike(f"%{location.strip()}%"))
    return query.order_by(models.Job.created_at.desc()).all()

@app.get("/api/external-jobs")
def external_jobs(search: str = "", city: str = ""):
    """Live real-company openings from company career pages (Greenhouse)."""
    try:
        jobs = get_external_jobs(search=search, city=city)
    except Exception:
        jobs = []
    return {"count": len(jobs), "jobs": jobs,
            "source": "Live openings from company career pages (Greenhouse)"}

@app.get("/api/jobs/{job_id}", response_model=schemas.JobOut)
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.get(models.Job, job_id)
    if not job: raise HTTPException(status_code=404, detail="Job not found.")
    return job

@app.post("/api/jobs", response_model=schemas.JobOut)
def create_job(data: schemas.JobCreate, user=Depends(recruiter_only), db: Session = Depends(get_db)):
    job = models.Job(**data.model_dump(), recruiter_id=user.id)
    db.add(job); db.commit(); db.refresh(job)
    return job

@app.post("/api/jobs/{job_id}/apply")
def apply_job(job_id: int, user=Depends(current_user), db: Session = Depends(get_db)):
    if user.role != "job_seeker": raise HTTPException(status_code=403, detail="Only job seekers can apply.")
    job = db.get(models.Job, job_id)
    if not job: raise HTTPException(status_code=404, detail="Job not found.")
    exists = db.query(models.Application).filter_by(job_id=job_id, applicant_id=user.id).first()
    if exists: raise HTTPException(status_code=409, detail="You have already applied for this job.")
    resume = db.query(models.Resume).filter_by(user_id=user.id).order_by(models.Resume.created_at.desc()).first()
    application = models.Application(job_id=job_id, applicant_id=user.id, resume_text=resume.extracted_text if resume else "")
    db.add(application); db.commit()
    return {"message": "Application submitted successfully.", "application_id": application.id}

@app.get("/api/applications/mine")
def my_applications(user=Depends(current_user), db: Session = Depends(get_db)):
    rows = db.query(models.Application).options(joinedload(models.Application.job)).filter_by(applicant_id=user.id).order_by(models.Application.created_at.desc()).all()
    return [{"id": a.id, "status": a.status, "created_at": a.created_at, "job": a.job} for a in rows]

@app.get("/api/recruiter/applications")
def recruiter_applications(user=Depends(recruiter_only), db: Session = Depends(get_db)):
    rows = db.query(models.Application).join(models.Job).options(joinedload(models.Application.job), joinedload(models.Application.applicant)).filter(models.Job.recruiter_id == user.id).order_by(models.Application.created_at.desc()).all()
    return [{"id": a.id, "status": a.status, "created_at": a.created_at, "job": a.job, "applicant": a.applicant} for a in rows]

@app.patch("/api/recruiter/applications/{application_id}")
def update_application(application_id: int, data: schemas.StatusUpdate, user=Depends(recruiter_only), db: Session = Depends(get_db)):
    allowed = {"Submitted", "Under Review", "Shortlisted", "Rejected", "Hired"}
    if data.status not in allowed: raise HTTPException(status_code=400, detail="Invalid application status.")
    app_row = db.query(models.Application).join(models.Job).filter(models.Application.id == application_id, models.Job.recruiter_id == user.id).first()
    if not app_row: raise HTTPException(status_code=404, detail="Application not found.")
    app_row.status = data.status; db.commit()
    return {"message": "Application status updated.", "status": app_row.status}

@app.post("/api/resume/upload", response_model=schemas.ResumeTextOut)
async def upload_resume(file: UploadFile = File(...), user=Depends(current_user), db: Session = Depends(get_db)):
    if user.role != "job_seeker": raise HTTPException(status_code=403, detail="Only job seekers can upload resumes.")
    if not file.filename.lower().endswith(".pdf"): raise HTTPException(status_code=400, detail="Please upload a PDF resume.")
    content = await file.read()
    if len(content) > 5 * 1024 * 1024: raise HTTPException(status_code=413, detail="Maximum resume size is 5 MB.")
    try:
        reader = PdfReader(BytesIO(content))
        extracted = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read this PDF. Please try another file.")
    if not extracted: raise HTTPException(status_code=400, detail="No selectable text found. Scanned PDFs need OCR and are not supported in this version.")
    resume = models.Resume(user_id=user.id, filename=file.filename, extracted_text=extracted[:30000])
    db.add(resume); db.commit(); db.refresh(resume)
    return resume

@app.get("/api/resume/latest", response_model=schemas.ResumeTextOut)
def latest_resume(user=Depends(current_user), db: Session = Depends(get_db)):
    resume = db.query(models.Resume).filter_by(user_id=user.id).order_by(models.Resume.created_at.desc()).first()
    if not resume: raise HTTPException(status_code=404, detail="Upload a resume first.")
    return resume

@app.post("/api/ai/resume-review")
def resume_review(user=Depends(current_user), db: Session = Depends(get_db)):
    resume = db.query(models.Resume).filter_by(user_id=user.id).order_by(models.Resume.created_at.desc()).first()
    if not resume: raise HTTPException(status_code=404, detail="Upload a PDF resume first.")
    prompt = f"Review this resume for a fresher applying to software/AI/backend roles. Give strengths, missing skills, ATS improvements, and a concise improved summary. Do not invent facts.\n\nRESUME:\n{resume.extracted_text[:12000]}"
    try:
        result = ask_groq(prompt)
    except RuntimeError as e:
        result = f"Groq is not configured yet. Add your key to .env to enable AI review.\n\nBasic resume check: {len(resume.extracted_text.split())} words extracted from {resume.filename}. Check that your resume includes a clear summary, skills, projects, education, and contact details."
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"AI provider error: {str(e)}")
    return {"review": result}

@app.post("/api/ai/interview")
def interview_questions(role: str, user=Depends(current_user)):
    if not role.strip(): raise HTTPException(status_code=400, detail="Enter a job role.")
    try:
        result = ask_groq(f"Create 10 interview questions for a fresher applying for {role}. Include a mix of technical and HR questions, with short hints for what a good answer should cover.")
    except RuntimeError as e:
        result = f"Groq is not configured. Add GROQ_API_KEY to .env.\n\nPractice these starter questions for {role}: Tell me about yourself; explain your strongest project; describe a technical challenge; explain REST APIs; how do you debug an issue?"
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"AI provider error: {str(e)}")
    return {"questions": result}

@app.post("/api/ai/match/{job_id}")
def match_resume(job_id: int, user=Depends(current_user), db: Session = Depends(get_db)):
    resume = db.query(models.Resume).filter_by(user_id=user.id).order_by(models.Resume.created_at.desc()).first()
    job = db.get(models.Job, job_id)
    if not resume: raise HTTPException(status_code=404, detail="Upload a resume first.")
    if not job: raise HTTPException(status_code=404, detail="Job not found.")
    prompt = f"Compare this resume with the job. Give a realistic match score from 0 to 100, matching skills, missing skills, and 3 improvement suggestions. Explain that the score is an estimate, not a hiring decision.\n\nJOB: {job.title} at {job.company}\n{job.description}\nSkills: {job.skills}\n\nRESUME:\n{resume.extracted_text[:10000]}"
    try:
        result = ask_groq(prompt)
    except RuntimeError:
        resume_words = set(resume.extracted_text.lower().replace("/", " ").replace(",", " ").split())
        job_words = set((job.title + " " + job.description + " " + job.skills).lower().replace("/", " ").replace(",", " ").split())
        overlap = len(resume_words & job_words)
        score = min(95, round(100 * overlap / max(len(job_words), 1)))
        result = f"Estimated keyword overlap: {score}%\n\nThis is a simple local keyword estimate, not an AI assessment. Add GROQ_API_KEY to .env for a more useful contextual comparison."
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"AI provider error: {str(e)}")
    return {"analysis": result}
