from __future__ import annotations

from math import ceil
from typing import Iterable

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from models.project import CATEGORIES, STATUSES


def main_menu_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Yangi loyiha qo‘shish", callback_data="add:start")
    builder.button(text="📂 Loyihalar ro‘yxati", callback_data="list:0")
    builder.button(text="🔍 Loyiha qidirish", callback_data="search:start")
    builder.button(text="🖼 Rasmlar albomlari", callback_data="media:galleries:0")
    builder.button(text="🎬 Videolar", callback_data="media:videos:0")
    builder.button(text="📦 APK fayllar", callback_data="media:apks:0")
    builder.button(text="⚙️ Admin panel", callback_data="admin:panel")
    builder.adjust(1, 2, 3, 1)
    return builder.as_markup()


def back_menu_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="⬅️ Bosh menyu", callback_data="menu:home")
    return builder.as_markup()


def categories_kb(prefix: str = "add:category") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for category in CATEGORIES:
        builder.button(text=f"📌 {category}", callback_data=f"{prefix}:{category}")
    builder.button(text="⬅️ Bekor qilish", callback_data="menu:home")
    builder.adjust(2, 2, 2, 2, 1)
    return builder.as_markup()


def statuses_kb(prefix: str = "add:status") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for status in STATUSES:
        builder.button(text=f"📊 {status}", callback_data=f"{prefix}:{status}")
    builder.button(text="⬅️ Bekor qilish", callback_data="menu:home")
    builder.adjust(2, 2, 1)
    return builder.as_markup()


def skip_kb(step: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="⏭ O‘tkazib yuborish", callback_data=f"skip:{step}")
    builder.button(text="⬅️ Bekor qilish", callback_data="menu:home")
    builder.adjust(1)
    return builder.as_markup()


def images_step_kb(count: int = 0) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=f"✅ Tugatish ({count} ta rasm)", callback_data="images:done")
    builder.button(text="⏭ Rasmsiz davom etish", callback_data="skip:images")
    builder.button(text="⬅️ Bekor qilish", callback_data="menu:home")
    builder.adjust(1)
    return builder.as_markup()


def confirm_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Saqlash", callback_data="confirm:save")
    builder.button(text="❌ Bekor qilish", callback_data="confirm:cancel")
    builder.adjust(2)
    return builder.as_markup()


def project_actions_kb(project: dict) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    pid = project["id"]
    if project.get("apk_file_id"):
        builder.button(text="📦 APK", callback_data=f"project:apk:{pid}")
    if int(project.get("images_count") or 0) > 0:
        builder.button(text="🖼 Gallery", callback_data=f"project:gallery:{pid}")
    if project.get("video_file_id"):
        builder.button(text="🎬 Video", callback_data=f"project:video:{pid}")
    if project.get("github_url"):
        builder.button(text="🔗 GitHub", url=project["github_url"])
    if project.get("demo_url"):
        builder.button(text="🌐 Demo", url=project["demo_url"])
    builder.button(text="✏️ Edit", callback_data=f"project:edit:{pid}")
    builder.button(text="🗑 Delete", callback_data=f"project:delete:{pid}")
    builder.button(text="⬅️ Orqaga", callback_data="list:0")
    builder.adjust(2, 2, 2, 1)
    return builder.as_markup()


def projects_list_kb(projects: Iterable[dict], page: int, total: int, prefix: str = "list") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for project in projects:
        builder.button(
            text=f"🚀 #{project['id']} {project['name'][:28]}",
            callback_data=f"project:view:{project['id']}",
        )
    pages = max(ceil(total / 5), 1)
    nav_buttons = []
    if page > 0:
        nav_buttons.append(InlineKeyboardButton(text="⬅️ Oldingi", callback_data=f"{prefix}:{page - 1}"))
    nav_buttons.append(InlineKeyboardButton(text=f"{page + 1}/{pages}", callback_data="noop"))
    if page + 1 < pages:
        nav_buttons.append(InlineKeyboardButton(text="Keyingi ➡️", callback_data=f"{prefix}:{page + 1}"))
    if nav_buttons:
        builder.row(*nav_buttons)
    builder.button(text="🔎 Filter", callback_data="filter:menu")
    builder.button(text="🏠 Bosh menyu", callback_data="menu:home")
    builder.adjust(1)
    return builder.as_markup()


def filter_menu_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="📌 Kategoriya bo‘yicha", callback_data="filter:category")
    builder.button(text="📊 Holat bo‘yicha", callback_data="filter:status")
    builder.button(text="📂 Barcha loyihalar", callback_data="list:0")
    builder.button(text="🏠 Bosh menyu", callback_data="menu:home")
    builder.adjust(1)
    return builder.as_markup()


def filter_categories_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for category in CATEGORIES:
        builder.button(text=f"📌 {category}", callback_data=f"listcat:{category}:0")
    builder.button(text="⬅️ Filter", callback_data="filter:menu")
    builder.adjust(2, 2, 2, 2, 1)
    return builder.as_markup()


def filter_statuses_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for status in STATUSES:
        builder.button(text=f"📊 {status}", callback_data=f"liststatus:{status}:0")
    builder.button(text="⬅️ Filter", callback_data="filter:menu")
    builder.adjust(2, 2, 1)
    return builder.as_markup()


def edit_menu_kb(project_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="📝 Nomi", callback_data=f"editfield:{project_id}:name")
    builder.button(text="📌 Kategoriya", callback_data=f"editfield:{project_id}:category")
    builder.button(text="📄 Tavsif", callback_data=f"editfield:{project_id}:description")
    builder.button(text="🧩 Versiya", callback_data=f"editfield:{project_id}:version")
    builder.button(text="📊 Holat", callback_data=f"editfield:{project_id}:status")
    builder.button(text="🔗 GitHub", callback_data=f"editfield:{project_id}:github_url")
    builder.button(text="🌐 Demo", callback_data=f"editfield:{project_id}:demo_url")
    builder.button(text="💬 Izoh", callback_data=f"editfield:{project_id}:note")
    builder.button(text="📦 APK almashtirish", callback_data=f"editfield:{project_id}:apk")
    builder.button(text="🎬 Video almashtirish", callback_data=f"editfield:{project_id}:video")
    builder.button(text="🖼 Rasmlar qo‘shish", callback_data=f"editfield:{project_id}:add_images")
    builder.button(text="⬅️ Kartaga qaytish", callback_data=f"project:view:{project_id}")
    builder.adjust(2, 2, 2, 2, 2, 1, 1)
    return builder.as_markup()


def delete_confirm_kb(project_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🗑 Ha, o‘chirish", callback_data=f"delete:yes:{project_id}")
    builder.button(text="⬅️ Yo‘q, qaytish", callback_data=f"project:view:{project_id}")
    builder.adjust(1)
    return builder.as_markup()
