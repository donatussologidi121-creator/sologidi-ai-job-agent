from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator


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
    fit_score: int = Field(ge=0, le=100)
    recommendation: Literal[
        "strong_match",
        "good_match",
        "possible_match",
        "not_recommended",
        "configuration_required",
    ]
    strengths: list[str]
    gaps: list[str]
    ats_keywords: list[str]
    sponsorship_risk: Literal["low", "medium", "high", "unknown"]
    rationale: str

    @field_validator("strengths", "gaps", "ats_keywords")
    @classmethod
    def clean_lists(cls, values: list[str]) -> list[str]:
        return list(dict.fromkeys(item.strip() for item in values if item.strip()))

    @field_validator("rationale")
    @classmethod
    def require_rationale(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("rationale must not be empty")
        return value


class ApprovalRequest(BaseModel):
    approved: bool
    notes: str | None = None


class ApplicationStatusRequest(BaseModel):
    status: Literal[
        "draft",
        "ready_for_review",
        "approved",
        "submitted",
        "interview",
        "offer",
        "rejected",
        "withdrawn",
    ]
    notes: str | None = None
