from __future__ import annotations

from typing import Any

import httpx
from fastapi import HTTPException

from app.config import Settings


class SupabaseService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.base_url = settings.supabase_url.rstrip("/")

    def _headers(self, prefer: str | None = None) -> dict[str, str]:
        if not self.settings.supabase_configured:
            raise HTTPException(
                status_code=503,
                detail="Supabase is not configured. Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY.",
            )
        headers = {
            "apikey": self.settings.supabase_service_role_key,
            "Authorization": f"Bearer {self.settings.supabase_service_role_key}",
            "Content-Type": "application/json",
        }
        if prefer:
            headers["Prefer"] = prefer
        return headers

    def _request(
        self,
        method: str,
        table: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
        prefer: str | None = None,
        extra_headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        headers = self._headers(prefer)
        if extra_headers:
            headers.update(extra_headers)
        url = f"{self.base_url}/rest/v1/{table}"
        response = httpx.request(method, url, params=params, json=json, headers=headers, timeout=30)
        if response.status_code >= 400:
            raise HTTPException(status_code=response.status_code, detail=response.text)
        return response

    @staticmethod
    def _rows(response: httpx.Response) -> list[dict[str, Any]]:
        if not response.content:
            return []
        return response.json()

    @staticmethod
    def _count(response: httpx.Response, fallback: int) -> int:
        content_range = response.headers.get("content-range")
        if content_range and "/" in content_range:
            total = content_range.rsplit("/", 1)[-1]
            if total.isdigit():
                return int(total)
        return fallback

    def create_job(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._rows(self._request("POST", "lead_jobs", json=payload, prefer="return=representation"))[0]

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        rows = self._rows(self._request("GET", "lead_jobs", params={"select": "*", "id": f"eq.{job_id}", "limit": "1"}))
        return rows[0] if rows else None

    def update_job(self, job_id: str, payload: dict[str, Any]) -> None:
        self._request("PATCH", "lead_jobs", params={"id": f"eq.{job_id}"}, json=payload)

    def insert_lead(self, payload: dict[str, Any]) -> dict[str, Any] | None:
        response = self._request(
            "POST",
            "leads",
            params={"on_conflict": "domain,source_query"},
            json=payload,
            prefer="resolution=merge-duplicates,return=representation",
        )
        rows = self._rows(response)
        return rows[0] if rows else None

    def list_leads(
        self,
        job_id: str,
        filters: dict[str, Any],
        limit: int = 100,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        params = {"select": "*", "job_id": f"eq.{job_id}", "order": "ai_lead_score.desc", "limit": str(limit), "offset": str(offset)}
        params.update(self._lead_filter_params(filters))
        response = self._request("GET", "leads", params=params, prefer="count=exact")
        rows = self._rows(response)
        return rows, self._count(response, len(rows))

    def list_leads_for_export(self, job_id: str, filters: dict[str, Any], limit: int = 1000) -> list[dict[str, Any]]:
        params = {"select": "*", "job_id": f"eq.{job_id}", "order": "ai_lead_score.desc", "limit": str(limit)}
        params.update(self._lead_filter_params(filters))
        return self._rows(self._request("GET", "leads", params=params))

    def _lead_filter_params(self, filters: dict[str, Any]) -> dict[str, str]:
        params: dict[str, str] = {}
        for key in ("quality_status", "niche", "city", "country"):
            if filters.get(key):
                params[key] = f"eq.{filters[key]}"
        for key in ("whatsapp_detected", "email_detected", "chatbot_detected", "booking_detected"):
            if filters.get(key) is not None:
                params[key] = f"eq.{str(filters[key]).lower()}"
        if filters.get("min_score") is not None:
            params["ai_lead_score"] = f"gte.{int(filters['min_score'])}"
        return params

    def refresh_job_counts(self, job_id: str) -> None:
        rows = self._rows(self._request("GET", "leads", params={"select": "quality_status", "job_id": f"eq.{job_id}"}))
        counts = {"qualified_count": 0, "needs_review_count": 0, "rejected_count": 0}
        for row in rows:
            status = row.get("quality_status")
            if status == "qualified":
                counts["qualified_count"] += 1
            elif status == "rejected":
                counts["rejected_count"] += 1
            else:
                counts["needs_review_count"] += 1
        self.update_job(job_id, counts)

    def create_dataset_package(self, payload: dict[str, Any], lead_ids: list[str]) -> dict[str, Any]:
        package = self._rows(self._request("POST", "dataset_packages", json=payload, prefer="return=representation"))[0]
        package_rows = [{"dataset_package_id": package["id"], "lead_id": lead_id} for lead_id in lead_ids]
        if package_rows:
            self._request("POST", "dataset_package_leads", json=package_rows)
        return package

    def list_dataset_packages(self) -> list[dict[str, Any]]:
        return self._rows(self._request("GET", "dataset_packages", params={"select": "*", "order": "created_at.desc"}))

    def get_dataset_package(self, package_id: str) -> dict[str, Any] | None:
        rows = self._rows(self._request("GET", "dataset_packages", params={"select": "*", "id": f"eq.{package_id}", "limit": "1"}))
        return rows[0] if rows else None

    def get_dataset_package_leads(self, package_id: str) -> list[dict[str, Any]]:
        rows = self._rows(
            self._request(
                "GET",
                "dataset_package_leads",
                params={"select": "leads(*)", "dataset_package_id": f"eq.{package_id}"},
            )
        )
        return [row["leads"] for row in rows if row.get("leads")]

    def select_package_leads(self, job_id: str, min_score: int, lead_limit: int) -> list[dict[str, Any]]:
        return self._rows(
            self._request(
                "GET",
                "leads",
                params={
                    "select": "*",
                    "job_id": f"eq.{job_id}",
                    "quality_status": "neq.rejected",
                    "ai_lead_score": f"gte.{min_score}",
                    "order": "ai_lead_score.desc",
                    "limit": str(lead_limit),
                },
            )
        )
