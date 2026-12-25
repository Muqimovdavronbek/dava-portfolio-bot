from __future__ import annotations

import logging

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, ErrorEvent, Message

from config import Config
from database import Database
from keyboards.inline import back_menu_kb, main_menu_kb
from services.texts import dashboard_text, welcome_text

router = Router(name="common")
logger = logging.getLogger(__name__)


def is_admin(user_id: int | None, config: Config) -> bool:
    return bool(user_id and user_id in config.admin_ids)


async def deny_message(message: Message) -> None:
    await message.answer(
        "🔒 Bu bot shaxsiy portfolio boshqaruvi uchun. Sizga admin ruxsati berilmagan."
    )


async def deny_callback(callback: CallbackQuery) -> None:
    await callback.answer("Sizga ruxsat yo‘q.", show_alert=True)


@router.message(F.text == "/start")
async def start_handler(message: Message, state: FSMContext, db: Database, config: Config) -> None:
    if not is_admin(message.from_user.id if message.from_user else None, config):
        await deny_message(message)
        return
    await state.clear()
    stats = await db.stats()
    await message.answer(welcome_text(), reply_markup=main_menu_kb())
    await message.answer(dashboard_text(stats), reply_markup=main_menu_kb())


@router.callback_query(F.data == "menu:home")
async def home_callback(callback: CallbackQuery, state: FSMContext, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    await state.clear()
    stats = await db.stats()
    try:
        await callback.message.edit_text(dashboard_text(stats), reply_markup=main_menu_kb())
    except TelegramBadRequest:
        await callback.message.answer(dashboard_text(stats), reply_markup=main_menu_kb())
    await callback.answer()


@router.callback_query(F.data == "noop")
async def noop(callback: CallbackQuery) -> None:
    await callback.answer()


@router.message(F.text == "/id")
async def my_id(message: Message) -> None:
    user_id = message.from_user.id if message.from_user else 0
    await message.answer(f"🆔 Sizning Telegram ID: <code>{user_id}</code>")


@router.message(F.text == "/help")
async def help_handler(message: Message, config: Config) -> None:
    if not is_admin(message.from_user.id if message.from_user else None, config):
        await deny_message(message)
        return
    await message.answer(
        "📘 <b>Yordam</b>\n\n"
        "• /start — bosh menyu\n"
        "• /id — Telegram ID ko‘rish\n\n"
        "Loyiha qo‘shish jarayonida bot savollarni ketma-ket beradi. "
        "Rasmlarni bir nechta yuboring, so‘ng <b>Tugatish</b> tugmasini bosing.",
        reply_markup=back_menu_kb(),
    )


@router.error()
async def error_handler(event: ErrorEvent) -> bool:
    logger.exception("Unhandled error: %s", event.exception)
    update = event.update
    try:
        callback_query = getattr(update, "callback_query", None)
        message = getattr(update, "message", None) or (callback_query.message if callback_query else None)
        if message:
            await message.answer(
                "⚠️ Kutilmagan xatolik yuz berdi. Bot to‘xtab qolmadi. "
                "Iltimos, /start bosib qayta urinib ko‘ring."
            )
    except Exception:
        logger.exception("Failed to send error message")
    return True
