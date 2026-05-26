from __future__ import annotations

import re
from bs4 import BeautifulSoup


EMAIL_RE = re.compile(r"(?<![\w.-])[\w.+-]+@[\w-]+(?:\.[\w-]+)+(?![\w.-])", re.I)
PHONE_RE = re.compile(r"(?:(?:\+|00)?\d[\d\s().-]{7,}\d)")


def extract_emails(text: str, soup: BeautifulSoup | None = None) -> list[str]:
    values = set(EMAIL_RE.findall(text or ""))
    if soup:
        for link in soup.select('a[href^="mailto:"]'):
            email = link.get("href", "").replace("mailto:", "").split("?")[0].strip()
            if email:
                values.add(email)
    return sorted(values)


def extract_phones(text: str, soup: BeautifulSoup | None = None) -> list[str]:
    values = set()
    for phone in PHONE_RE.findall(text or ""):
        normalized = re.sub(r"\s+", " ", phone).strip(" .-()")
        digit_count = len(re.sub(r"\D", "", normalized))
        if 8 <= digit_count <= 16:
            values.add(normalized)
    if soup:
        for link in soup.select('a[href^="tel:"]'):
            phone = link.get("href", "").replace("tel:", "").strip()
            if phone:
                values.add(phone)
    return sorted(values)


def extract_social_links(soup: BeautifulSoup) -> dict[str, str | None]:
    instagram = None
    linkedin = None
    for link in soup.select("a[href]"):
        href = link.get("href", "")
        if "instagram.com" in href and not instagram:
            instagram = href
        if "linkedin.com" in href and not linkedin:
            linkedin = href
    return {"instagram": instagram, "linkedin": linkedin}


def extract_whatsapp(text: str, soup: BeautifulSoup | None = None) -> str | None:
    if soup:
        for link in soup.select("a[href]"):
            href = link.get("href", "")
            label = link.get_text(" ", strip=True)
            if "wa.me/" in href or "api.whatsapp.com" in href or "whatsapp" in label.lower():
                return href
    lowered = (text or "").lower()
    if "whatsapp" not in lowered and "wa " not in lowered:
        return None
    phones = extract_phones(text)
    return phones[0] if phones else "WhatsApp mentioned"
