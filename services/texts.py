from __future__ import annotations

from html import escape
from typing import Any

from models.project import STATUS_EMOJIS


def yes_no(value: Any) -> str:
    return "mavjud" if value else "mavjud emas"


def platform_label(project: dict[str, Any]) -> str:
    if project.get("apk_file_id"):
        return "Android APK"
    category = (project.get("category") or "").strip()
    mapping = {
        "Flutter": "Mobile / Multiplatform",
        "Web": "Web",
        "AI": "AI / Python",
        "Telegram Bot": "Telegram Bot",
        "Unity Game": "Unity / Cross-platform",
        "Backend": "Backend API",
        "Portfolio": "Portfolio",
    }
    return mapping.get(category, "Cross-platform")


def project_card(project: dict[str, Any]) -> str:
    name = escape(project.get("name") or "Nomsiz loyiha")
    category = escape(project.get("category") or "Boshqa")
    status = escape(project.get("status") or "Demo")
    version = escape(project.get("version") or "v1.0.0")
    description = escape(project.get("description") or "Tavsif kiritilmagan.")
    created_at = escape(project.get("created_at") or "")
    note = project.get("note")
    images_count = int(project.get("images_count") or 0)
    media_parts = []
    if images_count:
        media_parts.append(f"{images_count} ta rasm")
    if project.get("video_file_id"):
        media_parts.append("video")
    if not media_parts:
        media_parts.append("kiritilmagan")

    github_text = "GitHub" if project.get("github_url") else "kiritilmagan"
    demo_text = "Demo" if project.get("demo_url") else "kiritilmagan"
    status_emoji = STATUS_EMOJIS.get(project.get("status"), "📊")
    platform = escape(platform_label(project))
    note_block = f"\n\n💬 <b>Izoh:</b>\n{escape(note)}" if note else ""

    return (
        f"🚀 <b>{name}</b>\n\n"
        f"━━━━━━━━━━━━━━\n\n"
        f"🆔 <b>Loyiha ID:</b> <code>{project['id']}</code>\n"
        f"📌 <b>Yo‘nalish:</b> {category}\n"
        f"{status_emoji} <b>Holat:</b> {status}\n"
        f"📱 <b>Platforma:</b> {platform}\n"
        f"🧩 <b>Versiya:</b> {version}\n"
        f"📦 <b>APK:</b> {yes_no(project.get('apk_file_id'))}\n"
        f"🖼 <b>Media:</b> {escape(' + '.join(media_parts))}\n"
        f"🔗 <b>Manbalar:</b> {github_text} / {demo_text}\n"
        f"🗓 <b>Sana:</b> {created_at}\n\n"
        f"📝 <b>Tavsif:</b>\n{description}"
        f"{note_block}\n\n"
        f"━━━━━━━━━━━━━━"
    )


def short_project_row(project: dict[str, Any]) -> str:
    name = escape(str(project["name"]))
    category = escape(str(project["category"]))
    status = escape(str(project["status"]))
    return f"#{project['id']} — {name} | {category} | {status}"


def welcome_text() -> str:
    return (
        "👋 <b>Assalomu alaykum!</b>\n\n"
        "Bu bot sizning barcha loyihalaringizni tartibli saqlash uchun yaratilgan. "
        "APK, rasm, video va loyiha ma’lumotlarini bitta joyda boshqaring.\n\n"
        "Portfolio boshqaruv panelingizga xush kelibsiz."
    )


def dashboard_text(stats: dict[str, int]) -> str:
    return (
        "🏠 <b>Bosh menyu</b>\n\n"
        "Portfolio platformangiz statistikasi:\n\n"
        f"🚀 Loyihalar: <b>{stats['projects']}</b> ta\n"
        f"📦 APK fayllar: <b>{stats['apks']}</b> ta\n"
        f"🖼 Rasmlar: <b>{stats['images']}</b> ta\n"
        f"🎬 Videolar: <b>{stats['videos']}</b> ta\n\n"
        "Kerakli bo‘limni tanlang."
    )
