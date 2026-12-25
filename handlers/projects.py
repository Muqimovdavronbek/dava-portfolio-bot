from __future__ import annotations

from html import escape

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from config import Config
from database import Database
from handlers.common import deny_callback, deny_message, is_admin
from keyboards.inline import (
    back_menu_kb,
    categories_kb,
    delete_confirm_kb,
    edit_menu_kb,
    filter_categories_kb,
    filter_menu_kb,
    filter_statuses_kb,
    images_step_kb,
    main_menu_kb,
    project_actions_kb,
    projects_list_kb,
    skip_kb,
    statuses_kb,
)
from services.media import send_gallery
from services.texts import project_card, short_project_row
from services.validators import normalize_url, normalize_version
from states.project_states import EditProject, SearchProject

router = Router(name="projects")

PAGE_SIZE = 5
TEXT_FIELDS = {
    "name": "loyiha nomini",
    "description": "tavsifni",
    "version": "versiyani",
    "github_url": "GitHub linkni",
    "demo_url": "Demo linkni",
    "note": "qo‘shimcha izohni",
}


async def render_projects_page(
    callback: CallbackQuery,
    db: Database,
    *,
    page: int = 0,
    prefix: str = "list",
    title: str = "📂 Loyihalar ro‘yxati",
    category: str | None = None,
    status: str | None = None,
    search: str | None = None,
    with_images: bool | None = None,
    with_video: bool | None = None,
    with_apk: bool | None = None,
) -> None:
    total = await db.count_projects(
        category=category,
        status=status,
        search=search,
        with_images=with_images,
        with_video=with_video,
        with_apk=with_apk,
    )
    projects = await db.list_projects(
        page=page,
        limit=PAGE_SIZE,
        category=category,
        status=status,
        search=search,
        with_images=with_images,
        with_video=with_video,
        with_apk=with_apk,
    )

    if not projects:
        text = f"{title}\n\nHozircha loyiha topilmadi."
    else:
        rows = "\n".join(f"• {short_project_row(project)}" for project in projects)
        text = f"{title}\n\nJami: <b>{total}</b> ta\n\n{rows}\n\nKartani ochish uchun loyiha tugmasini bosing."

    try:
        await callback.message.edit_text(text, reply_markup=projects_list_kb(projects, page, total, prefix=prefix))
    except TelegramBadRequest:
        await callback.message.answer(text, reply_markup=projects_list_kb(projects, page, total, prefix=prefix))
    await callback.answer()


@router.callback_query(F.data.startswith("list:"))
async def list_projects(callback: CallbackQuery, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    page = int(callback.data.split(":")[1])
    await render_projects_page(callback, db, page=page)


@router.callback_query(F.data.startswith("listcat:"))
async def list_category(callback: CallbackQuery, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    _, category, page_raw = callback.data.split(":", 2)
    page = int(page_raw)
    await render_projects_page(
        callback,
        db,
        page=page,
        prefix=f"listcat:{category}",
        title=f"📌 Kategoriya: {category}",
        category=category,
    )


@router.callback_query(F.data.startswith("liststatus:"))
async def list_status(callback: CallbackQuery, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    _, status, page_raw = callback.data.split(":", 2)
    page = int(page_raw)
    await render_projects_page(
        callback,
        db,
        page=page,
        prefix=f"liststatus:{status}",
        title=f"📊 Holat: {status}",
        status=status,
    )


@router.callback_query(F.data == "filter:menu")
async def filter_menu(callback: CallbackQuery, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    await callback.message.edit_text("🔎 <b>Filter</b>\n\nLoyihalarni qanday ajratib ko‘ramiz?", reply_markup=filter_menu_kb())
    await callback.answer()


@router.callback_query(F.data == "filter:category")
async def filter_category(callback: CallbackQuery, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    await callback.message.edit_text("📌 Kategoriyani tanlang:", reply_markup=filter_categories_kb())
    await callback.answer()


@router.callback_query(F.data == "filter:status")
async def filter_status(callback: CallbackQuery, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    await callback.message.edit_text("📊 Holatni tanlang:", reply_markup=filter_statuses_kb())
    await callback.answer()


@router.callback_query(F.data == "search:start")
async def search_start(callback: CallbackQuery, state: FSMContext, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    await state.set_state(SearchProject.query)
    await callback.message.edit_text(
        "🔍 <b>Loyiha qidirish</b>\n\n"
        "Loyiha nomi, kategoriya yoki tavsifdan kalit so‘z yozing.",
        reply_markup=back_menu_kb(),
    )
    await callback.answer()


@router.message(SearchProject.query)
async def search_query(message: Message, state: FSMContext, db: Database, config: Config) -> None:
    if not is_admin(message.from_user.id if message.from_user else None, config):
        await deny_message(message)
        return
    query = (message.text or "").strip()
    if len(query) < 2:
        await message.answer("Qidiruv uchun kamida 2 ta belgi kiriting.")
        return
    await state.clear()
    total = await db.count_projects(search=query)
    projects = await db.list_projects(search=query, limit=10)
    if not projects:
        await message.answer(f"🔍 <b>{escape(query)}</b> bo‘yicha loyiha topilmadi.", reply_markup=main_menu_kb())
        return
    rows = "\n".join(f"• {short_project_row(project)}" for project in projects)
    await message.answer(
        f"🔍 <b>Qidiruv natijasi:</b> {escape(query)}\n\nJami: <b>{total}</b> ta\n\n{rows}",
        reply_markup=projects_list_kb(projects, 0, min(total, 10), prefix="list"),
    )


@router.callback_query(F.data.startswith("project:view:"))
async def view_project(callback: CallbackQuery, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    project_id = int(callback.data.split(":")[-1])
    project = await db.get_project(project_id)
    if not project:
        await callback.answer("Loyiha topilmadi.", show_alert=True)
        return
    try:
        await callback.message.edit_text(project_card(project), reply_markup=project_actions_kb(project))
    except TelegramBadRequest:
        await callback.message.answer(project_card(project), reply_markup=project_actions_kb(project))
    await callback.answer()


@router.callback_query(F.data.startswith("project:apk:"))
async def send_apk(callback: CallbackQuery, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    project_id = int(callback.data.split(":")[-1])
    project = await db.get_project(project_id)
    if not project or not project.get("apk_file_id"):
        await callback.answer("APK topilmadi.", show_alert=True)
        return
    caption = (
        f"📦 <b>{escape(project['name'])}</b> APK\n\n"
        f"🧩 Versiya: <b>{escape(project['version'])}</b>\n"
        f"🆔 Loyiha ID: <code>{project['id']}</code>\n"
        f"📄 Fayl: {escape(project.get('apk_file_name') or 'project.apk')}"
    )
    await callback.message.answer_document(project["apk_file_id"], caption=caption)
    await callback.answer("APK yuborildi")


@router.callback_query(F.data.startswith("project:gallery:"))
async def show_gallery(callback: CallbackQuery, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    project_id = int(callback.data.split(":")[-1])
    project = await db.get_project(project_id)
    if not project:
        await callback.answer("Loyiha topilmadi.", show_alert=True)
        return
    images = await db.get_images(project_id)
    await send_gallery(callback.bot, callback.message.chat.id, project, images)
    await callback.answer("Gallery yuborildi")


@router.callback_query(F.data.startswith("project:video:"))
async def send_video(callback: CallbackQuery, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    project_id = int(callback.data.split(":")[-1])
    project = await db.get_project(project_id)
    if not project or not project.get("video_file_id"):
        await callback.answer("Video topilmadi.", show_alert=True)
        return
    await callback.message.answer_video(
        project["video_file_id"],
        caption=(
            f"🎬 <b>{escape(project['name'])}</b> video preview\n\n"
            f"📌 {escape(project['category'])}\n"
            f"📊 {escape(project['status'])} | 🧩 {escape(project['version'])}\n"
            f"🆔 Loyiha ID: <code>{project['id']}</code>"
        ),
    )
    await callback.answer("Video yuborildi")


@router.callback_query(F.data.startswith("media:galleries:"))
async def galleries_list(callback: CallbackQuery, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    page = int(callback.data.split(":")[-1])
    await render_projects_page(
        callback,
        db,
        page=page,
        prefix="media:galleries",
        title="🖼 Rasmlar albomlari",
        with_images=True,
    )


@router.callback_query(F.data.startswith("media:videos:"))
async def videos_list(callback: CallbackQuery, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    page = int(callback.data.split(":")[-1])
    await render_projects_page(
        callback,
        db,
        page=page,
        prefix="media:videos",
        title="🎬 Videolar",
        with_video=True,
    )


@router.callback_query(F.data.startswith("media:apks:"))
async def apks_list(callback: CallbackQuery, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    page = int(callback.data.split(":")[-1])
    await render_projects_page(
        callback,
        db,
        page=page,
        prefix="media:apks",
        title="📦 APK fayllar",
        with_apk=True,
    )


@router.callback_query(F.data.startswith("project:delete:"))
async def delete_prompt(callback: CallbackQuery, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    project_id = int(callback.data.split(":")[-1])
    project = await db.get_project(project_id)
    if not project:
        await callback.answer("Loyiha topilmadi.", show_alert=True)
        return
    await callback.message.edit_text(
        f"🗑 <b>O‘chirishni tasdiqlang</b>\n\n"
        f"<b>{escape(project['name'])}</b> loyihasi va unga bog‘langan rasmlar bazadan o‘chiriladi.\n\n"
        f"Telegram file_id saqlanmasdan qoladi, lekin Telegramdagi yuborilgan fayllar avtomatik o‘chmaydi.",
        reply_markup=delete_confirm_kb(project_id),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("delete:yes:"))
async def delete_yes(callback: CallbackQuery, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    project_id = int(callback.data.split(":")[-1])
    deleted = await db.delete_project(project_id)
    if deleted:
        await callback.message.edit_text("✅ Loyiha o‘chirildi.", reply_markup=main_menu_kb())
        await callback.answer("O‘chirildi")
    else:
        await callback.answer("Loyiha topilmadi.", show_alert=True)


@router.callback_query(F.data.startswith("project:edit:"))
async def edit_menu(callback: CallbackQuery, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    project_id = int(callback.data.split(":")[-1])
    project = await db.get_project(project_id)
    if not project:
        await callback.answer("Loyiha topilmadi.", show_alert=True)
        return
    await callback.message.edit_text(
        f"✏️ <b>Edit</b>\n\nLoyiha: <b>{escape(project['name'])}</b>\nNimani o‘zgartiramiz?",
        reply_markup=edit_menu_kb(project_id),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("editfield:"))
async def edit_field(callback: CallbackQuery, state: FSMContext, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    _, project_raw, field = callback.data.split(":", 2)
    project_id = int(project_raw)
    project = await db.get_project(project_id)
    if not project:
        await callback.answer("Loyiha topilmadi.", show_alert=True)
        return

    if field == "category":
        await callback.message.edit_text("📌 Yangi kategoriyani tanlang:", reply_markup=categories_kb(prefix=f"editcategory:{project_id}"))
        await callback.answer()
        return
    if field == "status":
        await callback.message.edit_text("📊 Yangi holatni tanlang:", reply_markup=statuses_kb(prefix=f"editstatus:{project_id}"))
        await callback.answer()
        return
    if field == "apk":
        await state.update_data(project_id=project_id, field="apk")
        await state.set_state(EditProject.value)
        await callback.message.edit_text("📦 Yangi APK faylni yuboring.", reply_markup=skip_kb("edit_cancel"))
        await callback.answer()
        return
    if field == "video":
        await state.update_data(project_id=project_id, field="video")
        await state.set_state(EditProject.value)
        await callback.message.edit_text("🎬 Yangi videoni yuboring.", reply_markup=skip_kb("edit_cancel"))
        await callback.answer()
        return
    if field == "add_images":
        await state.update_data(project_id=project_id, images_added=0)
        await state.set_state(EditProject.replace_images)
        await callback.message.edit_text(
            "🖼 Qo‘shimcha rasmlarni yuboring. Tugatgach <b>Tugatish</b> tugmasini bosing.",
            reply_markup=images_step_kb(0),
        )
        await callback.answer()
        return

    await state.update_data(project_id=project_id, field=field)
    await state.set_state(EditProject.value)
    await callback.message.edit_text(
        f"✏️ Yangi {TEXT_FIELDS.get(field, 'qiymat')} kiriting.",
        reply_markup=skip_kb("edit_cancel"),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("editcategory:"))
async def edit_category(callback: CallbackQuery, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    _, project_raw, category = callback.data.split(":", 2)
    project_id = int(project_raw)
    await db.update_project(project_id, category=category)
    project = await db.get_project(project_id)
    await callback.message.edit_text(project_card(project), reply_markup=project_actions_kb(project))
    await callback.answer("Kategoriya yangilandi")


@router.callback_query(F.data.startswith("editstatus:"))
async def edit_status(callback: CallbackQuery, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    _, project_raw, status = callback.data.split(":", 2)
    project_id = int(project_raw)
    await db.update_project(project_id, status=status)
    project = await db.get_project(project_id)
    await callback.message.edit_text(project_card(project), reply_markup=project_actions_kb(project))
    await callback.answer("Holat yangilandi")


@router.callback_query(EditProject.value, F.data == "skip:edit_cancel")
async def edit_cancel(callback: CallbackQuery, state: FSMContext, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    data = await state.get_data()
    project_id = int(data.get("project_id", 0))
    await state.clear()
    project = await db.get_project(project_id)
    if project:
        await callback.message.edit_text(project_card(project), reply_markup=project_actions_kb(project))
    else:
        await callback.message.edit_text("Bekor qilindi.", reply_markup=main_menu_kb())
    await callback.answer()


@router.message(EditProject.value)
async def edit_value(message: Message, state: FSMContext, db: Database, config: Config) -> None:
    if not is_admin(message.from_user.id if message.from_user else None, config):
        await deny_message(message)
        return
    data = await state.get_data()
    project_id = int(data["project_id"])
    field = data["field"]

    if field == "apk":
        if not message.document:
            await message.answer("📦 Iltimos, APK faylni document sifatida yuboring.")
            return
        await db.update_project(project_id, apk_file_id=message.document.file_id, apk_file_name=message.document.file_name or "project.apk")
    elif field == "video":
        if not message.video:
            await message.answer("🎬 Iltimos, video yuboring.")
            return
        await db.update_project(project_id, video_file_id=message.video.file_id)
    elif field in {"github_url", "demo_url"}:
        url = normalize_url(message.text)
        if not url:
            await message.answer("Link noto‘g‘ri ko‘rinyapti. https:// bilan yuboring.")
            return
        await db.update_project(project_id, **{field: url})
    elif field == "version":
        await db.update_project(project_id, version=normalize_version(message.text or "v1.0.0"))
    else:
        value = (message.text or "").strip()
        if field in {"name", "description"} and len(value) < 2:
            await message.answer("Qiymat juda qisqa. Qayta kiriting.")
            return
        await db.update_project(project_id, **{field: value})

    await state.clear()
    project = await db.get_project(project_id)
    await message.answer("✅ Yangilandi.\n\n" + project_card(project), reply_markup=project_actions_kb(project))


@router.message(EditProject.replace_images, F.photo)
async def edit_add_image(message: Message, state: FSMContext, db: Database, config: Config) -> None:
    if not is_admin(message.from_user.id if message.from_user else None, config):
        await deny_message(message)
        return
    data = await state.get_data()
    project_id = int(data["project_id"])
    photo = message.photo[-1]
    await db.add_image(project_id, photo.file_id, photo.file_unique_id)
    count = int(data.get("images_added", 0)) + 1
    await state.update_data(images_added=count)
    if not message.media_group_id:
        await message.answer(f"🖼 Rasm qo‘shildi. Yangi qo‘shilgan: <b>{count}</b> ta", reply_markup=images_step_kb(count))


@router.callback_query(EditProject.replace_images, F.data.in_({"images:done", "skip:images"}))
async def edit_images_done(callback: CallbackQuery, state: FSMContext, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    data = await state.get_data()
    project_id = int(data["project_id"])
    await state.clear()
    project = await db.get_project(project_id)
    await callback.message.edit_text("✅ Rasmlar bo‘limi yangilandi.\n\n" + project_card(project), reply_markup=project_actions_kb(project))
    await callback.answer()
