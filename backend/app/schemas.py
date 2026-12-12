from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional

class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class ProfileIn(BaseModel):
    country: str = ""
    state: str = ""
    district: str = ""
    education_level: str = ""
    degree: str = ""
    specialization: str = ""
    university: str = ""
    graduation_year: Optional[int] = None
    score: Optional[float] = None
    skills: list[str] = []
    certifications: list[str] = []
    experience_years: float = 0
    languages: list[str] = []
    interests: list[str] = []
    preferred_domain: str = ""
    preferred_location: str = ""
    job_preference: str = "Any"
    age: Optional[int] = None

class JobIn(BaseModel):
    title: str
    organization: str
    domain: str = ""
    location: str = ""
    description: str = ""
    qualification: str = ""
    age_min: Optional[int] = None
    age_max: Optional[int] = None
    experience_years: Optional[float] = None
    required_skills: list[str] = []
    salary: str = "Not specified"
    application_start: Optional[str] = None
    application_deadline: Optional[str] = None
    official_url: str
    notification_url: str = ""
    source_name: str
    verified_at: str
    status: str = "active"

class AnswerIn(BaseModel):
    answers: dict[str, int]

class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=4000)

class JobBatchIn(BaseModel):
    jobs: list[JobIn] = Field(min_length=1, max_length=200)
