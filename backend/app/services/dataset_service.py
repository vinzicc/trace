from __future__ import annotations

from fastapi import HTTPException

from app.models.dataset_models import DatasetPackageCreateRequest
from app.services.supabase_service import SupabaseService


def create_dataset_package(db: SupabaseService, request: DatasetPackageCreateRequest) -> tuple[str, int]:
    job = db.get_job(request.job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    selected = db.select_package_leads(request.job_id, request.min_score, request.lead_limit)
    if not selected:
        raise HTTPException(status_code=400, detail="No eligible leads found for this package")
    package_payload = {
        "name": request.name,
        "description": request.description,
        "niche_pack": job.get("niche_pack"),
        "niche": job.get("niche"),
        "city": job.get("city"),
        "country": job.get("country"),
        "lead_count": len(selected),
        "export_type": request.export_type,
        "min_score": request.min_score,
        "subscription_cta_url": request.subscription_cta_url,
        "custom_request_url": request.custom_request_url,
    }
    package = db.create_dataset_package(package_payload, [lead["id"] for lead in selected])
    return package["id"], len(selected)
