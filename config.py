from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    bot_token: str
    admin_ids: set[int]
    db_path: str


def _parse_admin_ids(raw: str) -> set[int]:
    ids: set[int] = set()
    for item in raw.replace(";", ",").split(","):
        item = item.strip()
        if not item:
            continue
        if not item.isdigit():
            raise ValueError(f"ADMIN_IDS ichida noto'g'ri qiymat bor: {item}")
        ids.add(int(item))
    return ids


def load_config() -> Config:
    token = os.getenv("BOT_TOKEN", "").strip()
    admins_raw = os.getenv("ADMIN_IDS", "").strip()
    db_path = os.getenv("DB_PATH", "data/portfolio.db").strip()

    if not token or token == "PASTE_YOUR_BOT_TOKEN_HERE":
        raise ValueError("BOT_TOKEN .env faylda to'g'ri kiritilmagan.")

    admin_ids = _parse_admin_ids(admins_raw)
    if not admin_ids:
        raise ValueError("ADMIN_IDS .env faylda kiritilmagan. Masalan: ADMIN_IDS=123456789")

    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    return Config(bot_token=token, admin_ids=admin_ids, db_path=db_path)
