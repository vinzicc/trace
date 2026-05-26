from typing import Literal

from pydantic import BaseModel, Field


ExportType = Literal["free_sample", "starter_pack", "growth_pack", "subscription_pack", "custom_pack"]


class DatasetPackageCreateRequest(BaseModel):
    name: str = Field(..., min_length=3, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    job_id: str
    export_type: ExportType
    min_score: int = Field(default=70, ge=0, le=100)
    lead_limit: int = Field(default=100, ge=1, le=1000)
    subscription_cta_url: str | None = Field(default=None, max_length=500)
    custom_request_url: str | None = Field(default=None, max_length=500)


class DatasetPackageCreateResponse(BaseModel):
    dataset_package_id: str
    lead_count: int


class DatasetPackageResponse(BaseModel):
    id: str
    name: str
    description: str | None = None
    niche_pack: str | None = None
    niche: str | None = None
    city: str | None = None
    country: str | None = None
    lead_count: int = 0
    export_type: str
    min_score: int = 70
    subscription_cta_url: str | None = None
    custom_request_url: str | None = None
    created_at: str | None = None


class DatasetPackagesResponse(BaseModel):
    packages: list[DatasetPackageResponse]
