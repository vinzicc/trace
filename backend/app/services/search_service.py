from __future__ import annotations

import logging
import re

from ddgs import DDGS

from app.utils.url_utils import is_low_value_url, normalized_domain, normalize_url

logger = logging.getLogger(__name__)


def search_public_web(query: str, max_results: int) -> list[str]:
    urls: list[str] = []
    seen_domains: set[str] = set()
    queries = build_query_variants(query)
    try:
        for search_query in queries:
            with DDGS() as ddgs:
                for result in ddgs.text(search_query, max_results=max_results * 2, safesearch="moderate"):
                    href = result.get("href") or result.get("url")
                    normalized = normalize_url(href or "")
                    domain = normalized_domain(normalized or "")
                    if not normalized or not domain or domain in seen_domains or is_low_value_url(normalized):
                        continue
                    urls.append(normalized)
                    seen_domains.add(domain)
                    if len(urls) >= max_results:
                        return urls
    except Exception:
        logger.exception("DuckDuckGo search failed")
    return urls


def build_query_variants(query: str) -> list[str]:
    unquoted = re.sub(r'"([^"]+)"', r"\1", query)
    without_negative_terms = " ".join(part for part in unquoted.split() if not part.startswith("-"))
    variants = [query, unquoted, without_negative_terms]
    deduped: list[str] = []
    for variant in variants:
        cleaned = re.sub(r"\s+", " ", variant).strip()
        if cleaned and cleaned not in deduped:
            deduped.append(cleaned)
    return deduped
