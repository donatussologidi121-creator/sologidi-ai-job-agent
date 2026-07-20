from pydantic import BaseModel, EmailStr, Field

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class JobCreate(BaseModel):
    source: str = "manual"
    title: str
    company: str
    location: str | None = None
    country: str | None = None
    url: str
    description: str
    salary_text: str | None = None
    sponsorship_text: str | None = None

class JobMatchResponse(BaseModel):
    fit_score: int
    recommendation: str
    strengths: list[str]
    gaps: list[str]
    ats_keywords: list[str]
    sponsorship_risk: str
    rationale: str

class ApprovalRequest(BaseModel):
    approved: bool
    notes: str | None = None
