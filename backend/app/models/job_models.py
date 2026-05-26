from typing import Literal

from pydantic import BaseModel, Field


JobStatus = Literal["queued", "searching", "crawling", "extracting", "scoring", "completed", "failed"]


class JobCreateRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=300)
    niche_pack: str | None = Field(default=None, max_length=80)
    niche: str | None = Field(default=None, max_length=120)
    city: str | None = Field(default=None, max_length=120)
    country: str | None = Field(default=None, max_length=120)
    max_results: int = Field(default=50, ge=1, le=500)
    min_score: int = Field(default=70, ge=0, le=100)


class JobCreateResponse(BaseModel):
    job_id: str
    status: JobStatus


class JobResponse(BaseModel):
    id: str
    query: str
    niche_pack: str | None = None
    niche: str | None = None
    city: str | None = None
    country: str | None = None
    status: JobStatus
    total_urls: int = 0
    processed_urls: int = 0
    qualified_count: int = 0
    needs_review_count: int = 0
    rejected_count: int = 0
    error_message: str | None = None
    max_results: int = 50
    min_score: int = 70
    created_at: str | None = None
    updated_at: str | None = None
