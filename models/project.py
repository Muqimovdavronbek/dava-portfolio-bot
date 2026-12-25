from __future__ import annotations

from dataclasses import dataclass

CATEGORIES = [
    "Flutter",
    "Web",
    "AI",
    "Telegram Bot",
    "Unity Game",
    "Backend",
    "Portfolio",
    "Boshqa",
]

STATUSES = [
    "Demo",
    "Tayyor",
    "Testda",
    "Ishlanmoqda",
]

STATUS_EMOJIS = {
    "Demo": "🧪",
    "Tayyor": "✅",
    "Testda": "🔍",
    "Ishlanmoqda": "🛠",
}


@dataclass(slots=True)
class Project:
    id: int
    name: str
    category: str
    description: str
    apk_file_id: str | None
    apk_file_name: str | None
    video_file_id: str | None
    github_url: str | None
    demo_url: str | None
    version: str
    status: str
    note: str | None
    created_at: str
    updated_at: str
    images_count: int = 0
