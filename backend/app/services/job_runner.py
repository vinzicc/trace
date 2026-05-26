from __future__ import annotations

import asyncio
import logging
from typing import Any

from app.config import Settings
from app.services.ai_service import extract_lead_with_ai
from app.services.crawl_service import crawl_business
from app.services.scoring_service import quality_status, score_lead
from app.services.search_service import search_public_web
from app.services.supabase_service import SupabaseService
from app.utils.text_utils import first_non_empty

logger = logging.getLogger(__name__)


async def process_job(job_id: str, db: SupabaseService, settings: Settings) -> None:
    job = db.get_job(job_id)
    if not job:
        return
    try:
        db.update_job(job_id, {"status": "searching", "error_message": None})
        max_results = min(int(job.get("max_results") or settings.max_search_results), settings.max_search_results)
        urls = search_public_web(job["query"], max_results)
        db.update_job(job_id, {"status": "crawling", "total_urls": len(urls), "processed_urls": 0})

        if not urls:
            db.update_job(
                job_id,
                {
                    "status": "completed",
                    "error_message": "No public URLs found. Try a broader template or remove exact quotes/negative terms.",
                },
            )
            return

        semaphore = asyncio.Semaphore(max(1, min(settings.crawl_concurrency, 5)))
        processed = 0

        async def handle_url(url: str) -> None:
            nonlocal processed
            async with semaphore:
                try:
                    crawled = await crawl_business(url, settings.request_timeout_seconds)
                    if not crawled:
                        return
                    db.update_job(job_id, {"status": "extracting"})
                    lead = await build_lead(job, crawled, settings)
                    db.update_job(job_id, {"status": "scoring"})
                    db.insert_lead(lead)
                except Exception:
                    logger.exception("Failed processing URL %s", url)
                finally:
                    processed += 1
                    db.update_job(job_id, {"processed_urls": processed})
                    db.refresh_job_counts(job_id)
                    await asyncio.sleep(0.4)

        await asyncio.gather(*(handle_url(url) for url in urls))
        db.refresh_job_counts(job_id)
        db.update_job(job_id, {"status": "completed", "processed_urls": processed})
    except Exception as exc:
        logger.exception("Job failed")
        db.update_job(job_id, {"status": "failed", "error_message": str(exc)})


async def build_lead(job: dict[str, Any], crawled: dict[str, Any], settings: Settings) -> dict[str, Any]:
    ai_data = await extract_lead_with_ai(
        crawled.get("raw_text_preview") or "",
        crawled["website_url"],
        job["query"],
        job.get("niche_pack"),
        job.get("niche"),
        job.get("city"),
        job.get("country"),
        settings,
    )
    ai_data = ai_data or {}

    lead = {
        **crawled,
        "job_id": job["id"],
        "company_name": first_non_empty(ai_data.get("company_name"), crawled.get("company_name")),
        "core_offering": first_non_empty(ai_data.get("core_offering"), crawled.get("core_offering")),
        "email": first_non_empty(crawled.get("email"), ai_data.get("email")),
        "phone": first_non_empty(crawled.get("phone"), ai_data.get("phone")),
        "whatsapp": first_non_empty(crawled.get("whatsapp"), ai_data.get("whatsapp")),
        "niche_pack": job.get("niche_pack"),
        "niche": first_non_empty(ai_data.get("niche"), job.get("niche")),
        "city": first_non_empty(ai_data.get("city"), job.get("city")),
        "country": first_non_empty(ai_data.get("country"), job.get("country")),
        "manual_workflow_signal": first_non_empty(ai_data.get("manual_workflow_signal"), crawled.get("manual_workflow_signal")),
        "conversion_issue": first_non_empty(ai_data.get("conversion_issue"), crawled.get("conversion_issue")),
        "source_query": job["query"],
        "source_url": crawled["website_url"],
    }

    fallback_score, fallback_reason, fallback_pitch = score_lead(
        lead,
        job["query"],
        job.get("niche"),
        job.get("city"),
        job.get("country"),
    )
    ai_score = ai_data.get("ai_lead_score")
    try:
        score = int(ai_score) if ai_score is not None else fallback_score
    except (TypeError, ValueError):
        score = fallback_score
    score = max(0, min(100, score))
    lead["ai_lead_score"] = score
    lead["score_reason"] = first_non_empty(ai_data.get("score_reason"), fallback_reason)
    lead["best_pitch_angle"] = first_non_empty(ai_data.get("best_pitch_angle"), fallback_pitch)
    lead["quality_status"] = quality_status(score)
    lead["email_detected"] = bool(lead.get("email"))
    lead["phone_detected"] = bool(lead.get("phone"))
    lead["whatsapp_detected"] = bool(lead.get("whatsapp")) or bool(lead.get("whatsapp_detected"))
    return lead
