from __future__ import annotations

from urllib.parse import urljoin, urlparse, urlunparse


BLOCKED_EXTENSIONS = (
    ".pdf",
    ".jpg",
    ".jpeg",
    ".png",
    ".gif",
    ".webp",
    ".svg",
    ".mp4",
    ".mov",
    ".avi",
    ".zip",
    ".rar",
)

LOW_VALUE_HOSTS = (
    "facebook.com",
    "instagram.com",
    "linkedin.com",
    "youtube.com",
    "tiktok.com",
    "twitter.com",
    "x.com",
    "tokopedia.com",
    "shopee.co.id",
    "lazada",
    "indeed.",
    "glassdoor.",
    "jobstreet.",
    "karir.",
    "glints.",
)

LOW_VALUE_PATH_TERMS = (
    "career",
    "careers",
    "jobs",
    "job",
    "lowongan",
    "loker",
    "recruit",
    "rekrut",
    "magang",
    "login",
    "signin",
    "wp-login",
)


def normalize_url(url: str) -> str | None:
    parsed = urlparse(url.strip())
    if not parsed.scheme:
        parsed = urlparse(f"https://{url.strip()}")
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return None
    hostname = parsed.netloc.lower()
    if hostname.startswith("www."):
        hostname = hostname[4:]
    path = parsed.path.rstrip("/") or "/"
    return urlunparse((parsed.scheme.lower(), hostname, path, "", "", ""))


def normalized_domain(url: str) -> str | None:
    normalized = normalize_url(url)
    if not normalized:
        return None
    return urlparse(normalized).netloc.lower()


def is_low_value_url(url: str) -> bool:
    normalized = normalize_url(url)
    if not normalized:
        return True
    parsed = urlparse(normalized)
    host = parsed.netloc.lower()
    path = parsed.path.lower()
    if path.endswith(BLOCKED_EXTENSIONS):
        return True
    if any(blocked in host for blocked in LOW_VALUE_HOSTS):
        return True
    if any(term in path for term in LOW_VALUE_PATH_TERMS):
        return True
    return False


def same_domain(base_url: str, candidate_url: str) -> bool:
    return normalized_domain(base_url) == normalized_domain(candidate_url)


def absolute_url(base_url: str, href: str) -> str | None:
    if not href or href.startswith(("mailto:", "tel:", "javascript:", "#")):
        return None
    return normalize_url(urljoin(base_url, href))
