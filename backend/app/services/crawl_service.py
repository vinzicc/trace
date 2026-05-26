from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass

import httpx
from bs4 import BeautifulSoup

from app.services.signal_service import detect_signals
from app.utils.contact_utils import extract_emails, extract_phones, extract_social_links, extract_whatsapp
from app.utils.text_utils import clean_text, first_non_empty
from app.utils.url_utils import absolute_url, is_low_value_url, normalized_domain, same_domain

logger = logging.getLogger(__name__)

USER_AGENT = "TraceLeadFactory/0.1 (+public business lead research; respectful crawler)"
SECONDARY_TERMS = ("contact", "hubungi", "kontak", "about", "tentang", "booking", "appointment", "konsultasi")


@dataclass
class PageData:
    url: str
    html: str
    text: str
    soup: BeautifulSoup


async def fetch_page(client: httpx.AsyncClient, url: str) -> PageData | None:
    if is_low_value_url(url):
        return None
    try:
        response = await client.get(url, follow_redirects=True)
        content_type = response.headers.get("content-type", "")
        if response.status_code >= 400 or "text/html" not in content_type:
            return None
        html = response.text
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "noscript", "svg"]):
            tag.decompose()
        text = clean_text(soup.get_text(" ", strip=True), 12000)
        return PageData(str(response.url), html, text, soup)
    except Exception as exc:
        logger.info("Failed to fetch %s: %s", url, exc)
        return None


def find_secondary_urls(base_url: str, soup: BeautifulSoup) -> list[str]:
    candidates: list[str] = []
    seen: set[str] = set()
    for link in soup.select("a[href]"):
        label = link.get_text(" ", strip=True).lower()
        href = link.get("href", "").lower()
        if not any(term in f"{label} {href}" for term in SECONDARY_TERMS):
            continue
        url = absolute_url(base_url, link.get("href", ""))
        if not url or url in seen or not same_domain(base_url, url) or is_low_value_url(url):
            continue
        candidates.append(url)
        seen.add(url)
        if len(candidates) >= 3:
            break
    return candidates


async def crawl_business(url: str, timeout_seconds: int) -> dict | None:
    headers = {"User-Agent": USER_AGENT}
    timeout = httpx.Timeout(timeout_seconds)
    async with httpx.AsyncClient(headers=headers, timeout=timeout) as client:
        primary = await fetch_page(client, url)
        if not primary:
            return None
        await asyncio.sleep(0.25)
        pages = [primary]
        for secondary_url in find_secondary_urls(primary.url, primary.soup)[:3]:
            secondary = await fetch_page(client, secondary_url)
            if secondary:
                pages.append(secondary)
            await asyncio.sleep(0.25)

    combined_text = clean_text(" ".join(page.text for page in pages), 8000)
    combined_html = "\n".join(page.html for page in pages)
    primary_soup = primary.soup
    all_soup = BeautifulSoup(combined_html, "html.parser")
    signals = detect_signals(combined_html, combined_text, all_soup)
    emails = extract_emails(combined_text, all_soup)
    phones = extract_phones(combined_text, all_soup)
    whatsapp = extract_whatsapp(combined_text, all_soup)
    socials = extract_social_links(all_soup)

    title = first_non_empty(
        primary_soup.title.string.strip() if primary_soup.title and primary_soup.title.string else None,
        normalized_domain(primary.url),
    )
    description_tag = primary_soup.select_one('meta[name="description"]')
    description = description_tag.get("content", "").strip() if description_tag else None

    contact_page_url = next((page.url for page in pages if any(term in page.url.lower() for term in ("contact", "hubungi", "kontak"))), None)
    booking_page_url = next((page.url for page in pages if any(term in page.url.lower() for term in ("booking", "appointment", "konsultasi"))), None)

    return {
        "company_name": title,
        "website_url": primary.url,
        "domain": normalized_domain(primary.url),
        "core_offering": description,
        "email": emails[0] if emails else None,
        "phone": phones[0] if phones else None,
        "whatsapp": whatsapp,
        "instagram": socials["instagram"],
        "linkedin": socials["linkedin"],
        "contact_page_url": contact_page_url,
        "booking_page_url": booking_page_url,
        "email_detected": bool(emails),
        "phone_detected": bool(phones),
        "whatsapp_detected": bool(whatsapp) or bool(signals.get("whatsapp_detected")),
        "raw_text_preview": clean_text(combined_text, 1000),
        **signals,
    }
