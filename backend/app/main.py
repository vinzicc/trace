from __future__ import annotations

import asyncio
import logging
from typing import Literal

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from app.config import Settings, get_settings
from app.models.dataset_models import (
    DatasetPackageCreateRequest,
    DatasetPackageCreateResponse,
    DatasetPackageResponse,
    DatasetPackagesResponse,
)
from app.models.job_models import JobCreateRequest, JobCreateResponse, JobResponse
from app.models.lead_models import LeadsListResponse
from app.services.dataset_service import create_dataset_package
from app.services.export_service import build_metadata, render_csv, render_xlsx
from app.services.job_runner import process_job
from app.services.niche_packs import NICHE_PACKS
from app.services.supabase_service import SupabaseService

logging.basicConfig(level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)

app = FastAPI(title="Trace API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db(settings: Settings = Depends(get_settings)) -> SupabaseService:
    return SupabaseService(settings)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/niche-packs")
def niche_packs() -> dict[str, list[dict]]:
    return {"packs": NICHE_PACKS}


@app.post("/api/jobs", response_model=JobCreateResponse)
def create_job(
    request: JobCreateRequest,
    background_tasks: BackgroundTasks,
    db: SupabaseService = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> JobCreateResponse:
    payload = request.model_dump()
    payload["status"] = "queued"
    job = db.create_job(payload)
    background_tasks.add_task(lambda: asyncio.run(process_job(job["id"], db, settings)))
    return JobCreateResponse(job_id=job["id"], status=job["status"])


@app.get("/api/jobs/{job_id}", response_model=JobResponse)
def get_job(job_id: str, db: SupabaseService = Depends(get_db)) -> dict:
    job = db.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.get("/api/jobs/{job_id}/leads", response_model=LeadsListResponse)
def get_job_leads(
    job_id: str,
    quality_status: str | None = None,
    min_score: int | None = Query(default=None, ge=0, le=100),
    niche: str | None = None,
    city: str | None = None,
    country: str | None = None,
    whatsapp_detected: bool | None = None,
    email_detected: bool | None = None,
    chatbot_detected: bool | None = None,
    booking_detected: bool | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: SupabaseService = Depends(get_db),
) -> dict:
    if not db.get_job(job_id):
        raise HTTPException(status_code=404, detail="Job not found")
    filters = {
        "quality_status": quality_status,
        "min_score": min_score,
        "niche": niche,
        "city": city,
        "country": country,
        "whatsapp_detected": whatsapp_detected,
        "email_detected": email_detected,
        "chatbot_detected": chatbot_detected,
        "booking_detected": booking_detected,
    }
    leads, total = db.list_leads(job_id, filters, limit, offset)
    return {"leads": leads, "total": total}


@app.get("/api/jobs/{job_id}/export")
def export_job_leads(
    job_id: str,
    format: Literal["csv", "xlsx"] = "csv",
    export_preset: str | None = None,
    min_score: int | None = Query(default=None, ge=0, le=100),
    quality_status: str | None = None,
    db: SupabaseService = Depends(get_db),
) -> Response:
    job = db.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    filters = {
        "min_score": min_score if min_score is not None else job.get("min_score", 70),
        "quality_status": quality_status or "qualified",
    }
    leads = db.list_leads_for_export(job_id, filters)
    metadata = build_metadata(
        name=f"Trace export - {job.get('query')}",
        niche_pack=job.get("niche_pack"),
        niche=job.get("niche"),
        city=job.get("city"),
        country=job.get("country"),
        lead_count=len(leads),
        min_score=filters["min_score"],
    )
    filename = f"trace-job-{job_id}.{format}"
    if format == "xlsx":
        body = render_xlsx(leads, metadata, export_preset)
        return Response(
            body,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    body = render_csv(leads, metadata, export_preset)
    return Response(body, media_type="text/csv", headers={"Content-Disposition": f'attachment; filename="{filename}"'})


@app.post("/api/dataset-packages", response_model=DatasetPackageCreateResponse)
def create_package(request: DatasetPackageCreateRequest, db: SupabaseService = Depends(get_db)) -> dict:
    package_id, lead_count = create_dataset_package(db, request)
    return {"dataset_package_id": package_id, "lead_count": lead_count}


@app.get("/api/dataset-packages", response_model=DatasetPackagesResponse)
def list_packages(db: SupabaseService = Depends(get_db)) -> dict:
    return {"packages": db.list_dataset_packages()}


@app.get("/api/dataset-packages/{package_id}", response_model=DatasetPackageResponse)
def get_package(package_id: str, db: SupabaseService = Depends(get_db)) -> dict:
    package = db.get_dataset_package(package_id)
    if not package:
        raise HTTPException(status_code=404, detail="Dataset package not found")
    return package


@app.get("/api/dataset-packages/{package_id}/export")
def export_package(
    package_id: str,
    format: Literal["csv", "xlsx"] = "csv",
    db: SupabaseService = Depends(get_db),
) -> Response:
    package = db.get_dataset_package(package_id)
    if not package:
        raise HTTPException(status_code=404, detail="Dataset package not found")
    leads = db.get_dataset_package_leads(package_id)
    metadata = build_metadata(
        name=package["name"],
        niche_pack=package.get("niche_pack"),
        niche=package.get("niche"),
        city=package.get("city"),
        country=package.get("country"),
        lead_count=len(leads),
        min_score=package.get("min_score") or 70,
        subscription_cta_url=package.get("subscription_cta_url"),
        custom_request_url=package.get("custom_request_url"),
    )
    filename = f"trace-package-{package_id}.{format}"
    preset = package.get("export_type")
    if format == "xlsx":
        body = render_xlsx(leads, metadata, preset)
        return Response(
            body,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    body = render_csv(leads, metadata, preset)
    return Response(body, media_type="text/csv", headers={"Content-Disposition": f'attachment; filename="{filename}"'})
