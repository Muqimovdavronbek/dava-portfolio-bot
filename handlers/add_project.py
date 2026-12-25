from __future__ import annotations

from html import escape

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from config import Config
from database import Database
from handlers.common import deny_callback, deny_message, is_admin
from keyboards.inline import categories_kb, confirm_kb, images_step_kb, main_menu_kb, project_actions_kb, skip_kb, statuses_kb
from services.texts import project_card
from services.validators import normalize_url, normalize_version
from states.project_states import AddProject

router = Router(name="add_project")


@router.callback_query(F.data == "add:start")
async def add_start(callback: CallbackQuery, state: FSMContext, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    await state.clear()
    await state.set_state(AddProject.name)
    await callback.message.edit_text(
        "➕ <b>Yangi loyiha qo‘shish</b>\n\n"
        "1/11\n"
        "Loyiha nomini kiriting.\n\n"
        "Masalan: <code>Smart Ta’lim Platformasi</code>",
    )
    await callback.answer()


@router.message(AddProject.name)
async def add_name(message: Message, state: FSMContext, config: Config) -> None:
    if not is_admin(message.from_user.id if message.from_user else None, config):
        await deny_message(message)
        return
    name = (message.text or "").strip()
    if len(name) < 2:
        await message.answer("Loyiha nomi juda qisqa. Iltimos, aniqroq nom kiriting.")
        return
    await state.update_data(name=name)
    await state.set_state(AddProject.category)
    await message.answer("2/11\n📂 Kategoriyani tanlang:", reply_markup=categories_kb())


@router.callback_query(AddProject.category, F.data.startswith("add:category:"))
async def add_category(callback: CallbackQuery, state: FSMContext, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    category = callback.data.split(":", 2)[2]
    await state.update_data(category=category)
    await state.set_state(AddProject.description)
    await callback.message.edit_text(
        "3/11\n"
        "📝 Loyiha haqida qisqa va chiroyli tavsif yozing.\n\n"
        "Masalan: <i>Talabalar uchun dars, vazifa va reytinglarni bitta joyda boshqaradigan mobil platforma.</i>"
    )
    await callback.answer()


@router.message(AddProject.description)
async def add_description(message: Message, state: FSMContext, config: Config) -> None:
    if not is_admin(message.from_user.id if message.from_user else None, config):
        await deny_message(message)
        return
    description = (message.text or "").strip()
    if len(description) < 10:
        await message.answer("Tavsif juda qisqa. Kamida 10 ta belgi yozing.")
        return
    await state.update_data(description=description)
    await state.set_state(AddProject.apk)
    await message.answer(
        "4/11\n"
        "📦 APK faylni yuboring.\n\n"
        "Agar APK hali tayyor bo‘lmasa, <b>O‘tkazib yuborish</b> tugmasini bosing.",
        reply_markup=skip_kb("apk"),
    )


@router.message(AddProject.apk, F.document)
async def add_apk(message: Message, state: FSMContext, config: Config) -> None:
    if not is_admin(message.from_user.id if message.from_user else None, config):
        await deny_message(message)
        return
    document = message.document
    await state.update_data(apk_file_id=document.file_id, apk_file_name=document.file_name or "project.apk")
    await state.set_state(AddProject.images)
    await message.answer(
        "✅ APK qabul qilindi.\n\n"
        "5/11\n🖼 Endi loyiha rasmlarini yuboring. Bir nechta rasm yuborishingiz mumkin.\n\n"
        "Tugatgach <b>Tugatish</b> tugmasini bosing.",
        reply_markup=images_step_kb(0),
    )


@router.callback_query(AddProject.apk, F.data == "skip:apk")
async def skip_apk(callback: CallbackQuery, state: FSMContext, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    await state.update_data(apk_file_id=None, apk_file_name=None)
    await state.set_state(AddProject.images)
    await callback.message.edit_text(
        "5/11\n🖼 Loyiha rasmlarini yuboring. Bir nechta rasm yuborishingiz mumkin.\n\n"
        "Tugatgach <b>Tugatish</b> tugmasini bosing.",
        reply_markup=images_step_kb(0),
    )
    await callback.answer()


@router.message(AddProject.apk)
async def apk_wrong(message: Message) -> None:
    await message.answer("📦 Iltimos, APK faylni <b>document</b> sifatida yuboring yoki o‘tkazib yuboring.", reply_markup=skip_kb("apk"))


@router.message(AddProject.images, F.photo)
async def add_image(message: Message, state: FSMContext, config: Config) -> None:
    if not is_admin(message.from_user.id if message.from_user else None, config):
        await deny_message(message)
        return
    data = await state.get_data()
    images = data.get("images", [])
    photo = message.photo[-1]
    images.append({"file_id": photo.file_id, "file_unique_id": photo.file_unique_id})
    await state.update_data(images=images)
    if not message.media_group_id:
        await message.answer(f"🖼 Rasm qabul qilindi. Jami: <b>{len(images)}</b> ta", reply_markup=images_step_kb(len(images)))


@router.callback_query(AddProject.images, F.data.in_({"images:done", "skip:images"}))
async def finish_images(callback: CallbackQuery, state: FSMContext, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    data = await state.get_data()
    if callback.data == "skip:images" and not data.get("images"):
        await state.update_data(images=[])
    await state.set_state(AddProject.video)
    await callback.message.edit_text(
        "6/11\n🎬 Video yuboring yoki <b>O‘tkazib yuborish</b> tugmasini bosing.",
        reply_markup=skip_kb("video"),
    )
    await callback.answer()


@router.message(AddProject.images)
async def image_wrong(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    await message.answer(
        "🖼 Iltimos, rasm yuboring. Rasmlar tugagan bo‘lsa <b>Tugatish</b> tugmasini bosing.",
        reply_markup=images_step_kb(len(data.get("images", []))),
    )


@router.message(AddProject.video, F.video)
async def add_video(message: Message, state: FSMContext, config: Config) -> None:
    if not is_admin(message.from_user.id if message.from_user else None, config):
        await deny_message(message)
        return
    await state.update_data(video_file_id=message.video.file_id)
    await state.set_state(AddProject.github)
    await message.answer("7/11\n🔗 GitHub link yuboring.", reply_markup=skip_kb("github"))


@router.callback_query(AddProject.video, F.data == "skip:video")
async def skip_video(callback: CallbackQuery, state: FSMContext, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    await state.update_data(video_file_id=None)
    await state.set_state(AddProject.github)
    await callback.message.edit_text("7/11\n🔗 GitHub link yuboring.", reply_markup=skip_kb("github"))
    await callback.answer()


@router.message(AddProject.video)
async def video_wrong(message: Message) -> None:
    await message.answer("🎬 Iltimos, video yuboring yoki o‘tkazib yuboring.", reply_markup=skip_kb("video"))


@router.message(AddProject.github)
async def add_github(message: Message, state: FSMContext, config: Config) -> None:
    if not is_admin(message.from_user.id if message.from_user else None, config):
        await deny_message(message)
        return
    url = normalize_url(message.text)
    if not url:
        await message.answer("🔗 Link noto‘g‘ri ko‘rinyapti. Masalan: https://github.com/user/project", reply_markup=skip_kb("github"))
        return
    await state.update_data(github_url=url)
    await state.set_state(AddProject.demo)
    await message.answer("8/11\n🌐 Vercel yoki web demo link yuboring.", reply_markup=skip_kb("demo"))


@router.callback_query(AddProject.github, F.data == "skip:github")
async def skip_github(callback: CallbackQuery, state: FSMContext, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    await state.update_data(github_url=None)
    await state.set_state(AddProject.demo)
    await callback.message.edit_text("8/11\n🌐 Vercel yoki web demo link yuboring.", reply_markup=skip_kb("demo"))
    await callback.answer()


@router.message(AddProject.demo)
async def add_demo(message: Message, state: FSMContext, config: Config) -> None:
    if not is_admin(message.from_user.id if message.from_user else None, config):
        await deny_message(message)
        return
    url = normalize_url(message.text)
    if not url:
        await message.answer("🌐 Demo link noto‘g‘ri. Masalan: https://project.vercel.app", reply_markup=skip_kb("demo"))
        return
    await state.update_data(demo_url=url)
    await state.set_state(AddProject.version)
    await message.answer("9/11\n🧩 Versiyani kiriting.\n\nMasalan: <code>v1.0.0</code>")


@router.callback_query(AddProject.demo, F.data == "skip:demo")
async def skip_demo(callback: CallbackQuery, state: FSMContext, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    await state.update_data(demo_url=None)
    await state.set_state(AddProject.version)
    await callback.message.edit_text("9/11\n🧩 Versiyani kiriting.\n\nMasalan: <code>v1.0.0</code>")
    await callback.answer()


@router.message(AddProject.version)
async def add_version(message: Message, state: FSMContext, config: Config) -> None:
    if not is_admin(message.from_user.id if message.from_user else None, config):
        await deny_message(message)
        return
    await state.update_data(version=normalize_version(message.text or "v1.0.0"))
    await state.set_state(AddProject.status)
    await message.answer("10/11\n📊 Loyiha holatini tanlang:", reply_markup=statuses_kb())


@router.callback_query(AddProject.status, F.data.startswith("add:status:"))
async def add_status(callback: CallbackQuery, state: FSMContext, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    status = callback.data.split(":", 2)[2]
    await state.update_data(status=status)
    await state.set_state(AddProject.note)
    await callback.message.edit_text(
        "11/11\n💬 Qo‘shimcha izoh yozing yoki o‘tkazib yuboring.",
        reply_markup=skip_kb("note"),
    )
    await callback.answer()


@router.message(AddProject.note)
async def add_note(message: Message, state: FSMContext, config: Config) -> None:
    if not is_admin(message.from_user.id if message.from_user else None, config):
        await deny_message(message)
        return
    await state.update_data(note=(message.text or "").strip())
    await show_confirm(message, state)


@router.callback_query(AddProject.note, F.data == "skip:note")
async def skip_note(callback: CallbackQuery, state: FSMContext, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    await state.update_data(note=None)
    data = await state.get_data()
    fake_project = {**data, "id": "new", "created_at": "saqlangandan keyin", "images_count": len(data.get("images", []))}
    await state.set_state(AddProject.confirm)
    await callback.message.edit_text(
        "✅ <b>Tekshirib oling</b>\n\n" + project_card(fake_project),
        reply_markup=confirm_kb(),
    )
    await callback.answer()


async def show_confirm(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    fake_project = {**data, "id": "new", "created_at": "saqlangandan keyin", "images_count": len(data.get("images", []))}
    await state.set_state(AddProject.confirm)
    await message.answer("✅ <b>Tekshirib oling</b>\n\n" + project_card(fake_project), reply_markup=confirm_kb())


@router.callback_query(AddProject.confirm, F.data == "confirm:save")
async def save_project(callback: CallbackQuery, state: FSMContext, db: Database, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    data = await state.get_data()
    project_id = await db.add_project(data)
    await state.clear()
    project = await db.get_project(project_id)
    await callback.message.edit_text(
        "✅ <b>Loyiha saqlandi.</b>\n\n" + project_card(project),
        reply_markup=project_actions_kb(project),
    )
    await callback.answer("Saqlandi")


@router.callback_query(AddProject.confirm, F.data == "confirm:cancel")
async def cancel_project(callback: CallbackQuery, state: FSMContext, config: Config) -> None:
    if not is_admin(callback.from_user.id if callback.from_user else None, config):
        await deny_callback(callback)
        return
    await state.clear()
    await callback.message.edit_text("❌ Loyiha saqlanmadi.", reply_markup=main_menu_kb())
    await callback.answer()
