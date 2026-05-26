from __future__ import annotations

from bs4 import BeautifulSoup


PLATFORM_INDICATORS = [
    ("WordPress", ("wp-content", "wp-includes", "wordpress")),
    ("Shopify", ("cdn.shopify.com", "myshopify")),
    ("Wix", ("wixstatic", "wix.com")),
    ("Squarespace", ("squarespace",)),
    ("Webflow", ("webflow",)),
]

CHATBOT_INDICATORS = (
    "intercom",
    "tawk.to",
    "crisp.chat",
    "drift.com",
    "zendesk chat",
    "freshchat",
    "livechatinc",
    "chatbot",
    "whatsapp floating",
)

AI_INDICATORS = (
    "ai assistant",
    "virtual assistant",
    "automated assistant",
    "chatbot",
    "asisten virtual",
    "asisten ai",
)

BOOKING_TERMS = (
    "book appointment",
    "booking",
    "jadwal konsultasi",
    "appointment",
    "calendly",
    "setmore",
    "acuity",
    "konsultasi online",
    "buat janji",
    "reservasi",
)

MANUAL_TERMS = (
    "order via whatsapp",
    "book through whatsapp",
    "hubungi kami via whatsapp",
    "dm for booking",
    "call us to schedule",
    "chat admin",
    "konsultasi via whatsapp",
    "daftar via whatsapp",
    "pesan via whatsapp",
)


def detect_platform(html: str, soup: BeautifulSoup) -> str:
    body = html.lower()
    generator = soup.select_one('meta[name="generator"]')
    generator_content = generator.get("content", "").lower() if generator else ""
    haystack = f"{body} {generator_content}"
    for name, indicators in PLATFORM_INDICATORS:
        if any(indicator in haystack for indicator in indicators):
            return name
    return "Custom/unknown"


def detect_signals(html: str, text: str, soup: BeautifulSoup) -> dict[str, object]:
    lower = f"{html} {text}".lower()
    has_form = bool(soup.select("form")) and any(
        term in lower for term in ("email", "name", "message", "pesan", "nama", "hubungi")
    )
    whatsapp_detected = any(term in lower for term in ("wa.me", "api.whatsapp.com", "whatsapp"))
    booking_detected = any(term in lower for term in BOOKING_TERMS)
    chatbot_detected = any(term in lower for term in CHATBOT_INDICATORS)
    ai_detected = any(term in lower for term in AI_INDICATORS)
    manual_signal = next((term for term in MANUAL_TERMS if term in lower), None)

    conversion_issues: list[str] = []
    if manual_signal:
        conversion_issues.append("Manual WhatsApp consultation flow")
    if not chatbot_detected:
        conversion_issues.append("No chatbot detected")
    if has_form and not ai_detected:
        conversion_issues.append("Contact form exists but no automated qualification")
    if not booking_detected:
        conversion_issues.append("No visible booking system")
    if "wp-content" in lower and not booking_detected:
        conversion_issues.append("Old or manual WordPress conversion flow")

    return {
        "platform_signal": detect_platform(html, soup),
        "chatbot_detected": chatbot_detected,
        "ai_detected": ai_detected,
        "whatsapp_detected": whatsapp_detected,
        "booking_detected": booking_detected,
        "contact_form_detected": has_form,
        "manual_workflow_signal": manual_signal.title() if manual_signal else None,
        "conversion_issue": "; ".join(dict.fromkeys(conversion_issues)) if conversion_issues else None,
    }
