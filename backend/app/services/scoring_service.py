from __future__ import annotations

from app.utils.url_utils import is_low_value_url


HIGH_VALUE_TERMS = (
    "clinic",
    "klinik",
    "dental",
    "dentist",
    "law",
    "hukum",
    "real estate",
    "contractor",
    "interior",
    "consultant",
    "startup",
    "fertility",
    "aesthetic",
    "kecantikan",
)


def quality_status(score: int) -> str:
    if score >= 70:
        return "qualified"
    if score >= 50:
        return "needs_review"
    return "rejected"


def score_lead(lead: dict, query: str, niche: str | None, city: str | None, country: str | None) -> tuple[int, str, str]:
    score = 0
    reasons: list[str] = []
    haystack = " ".join(
        str(lead.get(key) or "")
        for key in ("company_name", "core_offering", "niche", "raw_text_preview", "website_url", "domain")
    ).lower()
    query_terms = f"{query} {niche or ''}".lower()

    if any(term in haystack or term in query_terms for term in HIGH_VALUE_TERMS):
        score += 20
        reasons.append("commercially valuable niche")

    if lead.get("whatsapp") or lead.get("email") or lead.get("phone"):
        score += 20
        reasons.append("public contact information found")
    else:
        score -= 20
        reasons.append("no contact information found")

    if lead.get("contact_page_url") or lead.get("booking_page_url"):
        score += 15
        reasons.append("contact or booking page exists")

    if not lead.get("chatbot_detected") and lead.get("manual_workflow_signal"):
        score += 15
        reasons.append("manual workflow with no automation detected")

    if lead.get("conversion_issue"):
        score += 15
        reasons.append("visible conversion improvement opportunity")

    if lead.get("instagram") or lead.get("linkedin"):
        score += 10
        reasons.append("social proof link found")

    if (city and city.lower() in haystack) or (country and country.lower() in haystack):
        score += 5
        reasons.append("matches target location")

    source_url = lead.get("source_url") or lead.get("website_url") or ""
    if is_low_value_url(source_url):
        score -= 30
        reasons.append("low-value or blocked source pattern")

    if niche and niche.lower() not in haystack and not any(term in haystack for term in HIGH_VALUE_TERMS):
        score -= 30
        reasons.append("weak niche relevance")

    if any(term in source_url.lower() for term in ("marketplace", "directory", "listing")):
        score -= 40
        reasons.append("appears to be a marketplace or aggregator")

    bounded_score = max(0, min(100, score))
    issue = lead.get("conversion_issue") or "Weak contact flow"
    pitch = lead.get("best_pitch_angle") or f"Offer conversion improvement around {issue.lower()}"
    return bounded_score, "; ".join(reasons), pitch
