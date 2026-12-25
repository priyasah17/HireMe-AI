"""Tests for request/response schema validation."""
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.schemas import JobCreate, RegisterIn


def test_register_accepts_valid_input():
    user = RegisterIn(full_name="Priya Sah", email="priya@example.com",
                      password="secret123", role="job_seeker")
    assert user.role == "job_seeker"


def test_register_rejects_bad_email_and_short_password():
    with pytest.raises(ValidationError):
        RegisterIn(full_name="Priya Sah", email="not-an-email",
                   password="secret123", role="job_seeker")
    with pytest.raises(ValidationError):
        RegisterIn(full_name="Priya Sah", email="priya@example.com",
                   password="short", role="job_seeker")


def test_job_create_defaults():
    job = JobCreate(title="Python Developer", company="Acme",
                    description="Build APIs with FastAPI and Python.")
    assert job.location == "Remote"
    assert job.job_type == "Full-time"
    assert job.skills == ""


def test_job_create_requires_real_description():
    with pytest.raises(ValidationError):
        JobCreate(title="Dev", company="Acme", description="short")
