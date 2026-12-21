from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional

class RegisterIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    role: str

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: str
    class Config:
        from_attributes = True

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut

class JobCreate(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    company: str = Field(min_length=2, max_length=160)
    location: str = "Remote"
    job_type: str = "Full-time"
    description: str = Field(min_length=10)
    skills: str = ""

class JobOut(BaseModel):
    id: int
    title: str
    company: str
    location: str
    job_type: str
    description: str
    skills: str
    recruiter_id: int
    created_at: datetime
    class Config:
        from_attributes = True

class ApplicationOut(BaseModel):
    id: int
    job_id: int
    applicant_id: int
    status: str
    created_at: datetime
    job: JobOut
    applicant: UserOut
    class Config:
        from_attributes = True

class StatusUpdate(BaseModel):
    status: str

class ResumeTextOut(BaseModel):
    id: int
    filename: str
    extracted_text: str
    class Config:
        from_attributes = True
