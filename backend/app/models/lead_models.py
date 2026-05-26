from pydantic import BaseModel


class LeadResponse(BaseModel):
    id: str
    company_name: str | None = None
    niche_pack: str | None = None
    niche: str | None = None
    city: str | None = None
    country: str | None = None
    website_url: str
    domain: str
    core_offering: str | None = None
    email: str | None = None
    phone: str | None = None
    whatsapp: str | None = None
    instagram: str | None = None
    linkedin: str | None = None
    contact_page_url: str | None = None
    booking_page_url: str | None = None
    platform_signal: str | None = None
    chatbot_detected: bool = False
    ai_detected: bool = False
    whatsapp_detected: bool = False
    email_detected: bool = False
    phone_detected: bool = False
    booking_detected: bool = False
    contact_form_detected: bool = False
    manual_workflow_signal: str | None = None
    conversion_issue: str | None = None
    ai_lead_score: int = 0
    score_reason: str | None = None
    best_pitch_angle: str | None = None
    source_query: str | None = None
    source_url: str | None = None
    quality_status: str = "needs_review"
    last_checked_at: str | None = None


class LeadsListResponse(BaseModel):
    leads: list[LeadResponse]
    total: int
