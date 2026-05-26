from __future__ import annotations


DANGEROUS_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def sanitize_cell(value: object) -> str:
    if value is None:
        return ""
    text = str(value).replace("\r\n", " ").replace("\n", " ").replace("\r", " ").strip()
    if text.startswith(DANGEROUS_PREFIXES):
        return f"'{text}"
    return text
