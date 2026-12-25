from __future__ import annotations

from aiogram import Bot
from aiogram.types import InputMediaPhoto


def chunks(items: list[dict], size: int = 10):
    for index in range(0, len(items), size):
        yield items[index:index + size]


async def send_gallery(bot: Bot, chat_id: int, project: dict, images: list[dict]) -> None:
    if not images:
        await bot.send_message(chat_id, "🖼 Bu loyiha uchun rasmlar hali yuklanmagan.")
        return

    for index, group in enumerate(chunks(images, 10), start=1):
        media = []
        for img_index, item in enumerate(group):
            caption = None
            if index == 1 and img_index == 0:
                caption = f"🖼 {project['name']} — gallery\nID: #{project['id']}"
            media.append(InputMediaPhoto(media=item["file_id"], caption=caption))
        await bot.send_media_group(chat_id=chat_id, media=media)
