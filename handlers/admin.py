from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery

from config import Config
from database import Database
from handlers.common import deny_callback, is_admin
from keyboards.inline import main_menu_kb

router = Router(name="admin")


@router.callback_query(F.data == "admin:panel")
async def admin_panel(callback: CallbackQuery, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    stats = await db.stats()
    admins = ", ".join(str(admin_id) for admin_id in sorted(config.admin_ids))
    await callback.message.edit_text(
        "⚙️ <b>Admin panel</b>\n\n"
        f"👤 Admin ID: <code>{admins}</code>\n"
        f"🚀 Loyihalar: <b>{stats['projects']}</b> ta\n"
        f"📦 APK: <b>{stats['apks']}</b> ta\n"
        f"🖼 Rasmlar: <b>{stats['images']}</b> ta\n"
        f"🎬 Video: <b>{stats['videos']}</b> ta\n\n"
        "Baza SQLite orqali saqlanadi. Fayllar Telegram file_id orqali bog‘langan.",
        reply_markup=main_menu_kb(),
    )
    await callback.answer()
