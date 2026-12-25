from __future__ import annotations

import re

URL_PATTERN = re.compile(r"^(https?://)?([\w-]+\.)+[\w-]{2,}(/\S*)?$", re.IGNORECASE)


def normalize_url(text: str | None) -> str | None:
    if not text:
        return None
    value = text.strip()
    if not value or value in {"-", "yo'q", "yoq", "none", "null"}:
        return None
    if not URL_PATTERN.match(value):
        return None
    if not value.startswith(("http://", "https://")):
        value = "https://" + value
    return value


def normalize_version(text: str) -> str:
    value = text.strip()
    if not value:
        return "v1.0.0"
    return value if value.lower().startswith("v") else f"v{value}"
