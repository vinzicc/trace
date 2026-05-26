from __future__ import annotations

import re


WHITESPACE_RE = re.compile(r"\s+")


def clean_text(value: str, max_chars: int | None = None) -> str:
    cleaned = WHITESPACE_RE.sub(" ", value or "").strip()
    if max_chars and len(cleaned) > max_chars:
        return cleaned[:max_chars].rsplit(" ", 1)[0]
    return cleaned


def first_non_empty(*values: str | None) -> str | None:
    for value in values:
        if value and value.strip():
            return value.strip()
    return None
