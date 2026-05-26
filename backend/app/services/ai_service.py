from __future__ import annotations

import json
import logging
from typing import Any

import httpx

from app.config import Settings

logger = logging.getLogger(__name__)


JSON_KEYS = {
    "company_name",
    "core_offering",
    "email",
    "phone",
    "whatsapp",
    "niche",
    "city",
    "country",
    "manual_workflow_signal",
    "conversion_issue",
    "ai_lead_score",
    "score_reason",
    "best_pitch_angle",
}


def _prompt(raw_text: str, url: str, query: str, niche_pack: str | None, niche: str | None, city: str | None, country: str | None) -> str:
    return f"""
Return strict JSON only. Do not include markdown.
Extract and score one public B2B lead from this public business website.
Do not fabricate contact information. If information is not found, use null.
Base scoring only on the provided page data and search context. Prefer conservative scoring.

Expected JSON schema:
{{
  "company_name": "string | null",
  "core_offering": "string | null",
  "email": "string | null",
  "phone": "string | null",
  "whatsapp": "string | null",
  "niche": "string | null",
  "city": "string | null",
  "country": "string | null",
  "manual_workflow_signal": "string | null",
  "conversion_issue": "string | null",
  "ai_lead_score": 0,
  "score_reason": "string",
  "best_pitch_angle": "string"
}}

Search context:
url: {url}
query: {query}
niche_pack: {niche_pack}
niche: {niche}
city: {city}
country: {country}

Public page text:
{raw_text[:8000]}
""".strip()


def parse_json_object(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        cleaned = cleaned.removeprefix("json").strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start >= 0 and end > start:
        cleaned = cleaned[start : end + 1]
    data = json.loads(cleaned)
    return {key: data.get(key) for key in JSON_KEYS}


async def extract_lead_with_ai(
    raw_text: str,
    url: str,
    query: str,
    niche_pack: str | None,
    niche: str | None,
    city: str | None,
    country: str | None,
    settings: Settings,
) -> dict[str, Any] | None:
    prompt = _prompt(raw_text, url, query, niche_pack, niche, city, country)
    try:
        if settings.ai_provider == "gemini" and settings.gemini_api_key:
            return await _call_gemini(prompt, settings.gemini_api_key, settings.gemini_model)
        if settings.ai_provider == "groq" and settings.groq_api_key:
            return await _call_groq(prompt, settings.groq_api_key, settings.groq_model)
    except httpx.HTTPStatusError as exc:
        logger.warning(
            "AI extraction failed with %s from %s provider; falling back to rules",
            exc.response.status_code,
            settings.ai_provider,
        )
    except Exception:
        logger.exception("AI extraction failed; falling back to rules")
    return None


async def _call_gemini(prompt: str, api_key: str, model: str) -> dict[str, Any]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.1},
    }
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(url, params={"key": api_key}, json=payload)
        response.raise_for_status()
    text = response.json()["candidates"][0]["content"]["parts"][0]["text"]
    return parse_json_object(text)


async def _call_groq(prompt: str, api_key: str, model: str) -> dict[str, Any]:
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "Return strict JSON only."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.1,
        "response_format": {"type": "json_object"},
    }
    headers = {"Authorization": f"Bearer {api_key}"}
    async with httpx.AsyncClient(timeout=30, headers=headers) as client:
        response = await client.post("https://api.groq.com/openai/v1/chat/completions", json=payload)
        response.raise_for_status()
    text = response.json()["choices"][0]["message"]["content"]
    return parse_json_object(text)
