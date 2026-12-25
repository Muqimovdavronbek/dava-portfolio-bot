"""Rebuild README artwork. UI mockups are labelled demo illustrations, not live screenshots."""
from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

FONT = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
BOLD = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(BOLD if bold else FONT), size)


def text(draw: ImageDraw.ImageDraw, xy: tuple[int, int], value: str, size: int = 24, fill: str = "#E9F3FF", bold: bool = False) -> None:
    draw.text(xy, value, font=font(size, bold), fill=fill)


def rounded(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], fill: str, radius: int = 22, outline: str | None = None, width: int = 2) -> None:
    draw.rounded_rectangle(box, radius, fill=fill, outline=outline, width=width)


def build_banner() -> None:
    im = Image.new("RGB", (1440, 760), "#071322")
    d = ImageDraw.Draw(im)
    for x in range(0, 1440, 48):
        d.line((x, 0, x, 760), fill="#0C1C2E")
    for y in range(0, 760, 48):
        d.line((0, y, 1440, y), fill="#0C1C2E")

    rounded(d, (64, 56, 448, 100), "#103E47", 18, "#256C78")
    text(d, (84, 67), "PYTHON  /  AIOGRAM 3  /  SQLITE", 18, "#70E5DB", True)

    text(d, (64, 128), "Dava Portfolio Bot", 76, bold=True)
    text(d, (68, 232), "APK, rasm albomi, video va linklar. Bitta Telegram portfolio ombori.", 28, "#A3B9CD")

    steps = [
        ("01", "Loyiha qo‘shing", "11 bosqichli FSM orqali\nnom, kategoriya, tavsif, link"),
        ("02", "Media va APK", "Telegram file_id orqali\nrasm, video va APK saqlash"),
        ("03", "Karta va qidiruv", "Kategoriya, holat, qidiruv,\ntahrirlash va tezkor yuklash"),
    ]
    for i, (num, title, body) in enumerate(steps):
        x = 64 + i * 448
        rounded(d, (x, 326, x + 416, 548), "#102237", 22, "#24425D")
        text(d, (x + 28, 352), num, 34, "#52D9CB", True)
        text(d, (x + 28, 408), title, 28, bold=True)
        for line_i, line in enumerate(body.split("\n")):
            text(d, (x + 28, 460 + line_i * 30), line, 20, "#A3B9CD")
        if i < 2:
            d.line((x + 422, 437, x + 440, 437), fill="#52D9CB", width=3)
            d.polygon([(x + 440, 437), (x + 432, 430), (x + 432, 444)], fill="#52D9CB")

    labels = ["Faqat admin ruxsati", "SQLite baza + kaskad o‘chirish", "10 talik rasm galereyasi"]
    for i, label in enumerate(labels):
        x = 64 + i * 448
        d.ellipse((x, 604, x + 12, 616), fill="#52D9CB")
        text(d, (x + 24, 594), label, 22, "#BBD0E3")

    text(d, (66, 692), "Ochiq kod  •  O‘zbekcha va inglizcha qo‘llanma  •  Linux / Windows", 20, "#738EA6")
    im.save(ASSETS / "banner.png", optimize=True)


def build_project_card_demo() -> None:
    im = Image.new("RGB", (1040, 1120), "#081522")
    d = ImageDraw.Draw(im)

    text(d, (48, 34), "LOYIHA KARTASI QANDAY KO‘RINADI?", 25, "#65DFD2", True)
    text(d, (48, 76), "Telegram inline interfeysining namuna rasmi", 21, "#9FB3C7")

    # Phone/chat container
    rounded(d, (48, 128, 992, 1068), "#12263A", 28, "#28415A")

    # Header bar
    d.ellipse((78, 154, 142, 218), fill="#1E7E8C")
    text(d, (92, 171), "DP", 24, bold=True)
    text(d, (162, 158), "Dava Portfolio Bot", 28, bold=True)
    text(d, (162, 195), "shaxsiy portfolio boshqaruvi", 19, "#80B3CE")
    d.line((74, 240, 966, 240), fill="#2A4259", width=2)

    # Message bubble with project card
    rounded(d, (78, 266, 962, 742), "#193047", 20, "#2E4E6E")
    text(d, (108, 290), "Smart Ta’lim Platformasi", 30, "#FFFFFF", True)
    d.line((108, 338, 932, 338), fill="#33587A", width=2)

    rows = [
        ("Loyiha ID:", "#12"),
        ("Yo‘nalish:", "Flutter"),
        ("Holat:", "Tayyor"),
        ("Platforma:", "Android APK"),
        ("Versiya:", "v1.4.0"),
        ("APK:", "mavjud"),
        ("Media:", "4 ta rasm + video"),
        ("Manbalar:", "GitHub / Demo"),
    ]
    for idx, (k, v) in enumerate(rows):
        col = idx % 2
        row = idx // 2
        rx = 108 + col * 410
        ry = 358 + row * 48
        text(d, (rx, ry), k, 20, "#7CE3D8", True)
        text(d, (rx + 135, ry), v, 20, "#E9F3FF")

    text(d, (108, 566), "Tavsif:", 21, "#7CE3D8", True)
    text(d, (108, 600), "Talabalar uchun dars jadvali, vazifalar va reytinglarni", 20, "#D3E4F4")
    text(d, (108, 632), "bitta joyda boshqaradigan mobil va web platforma.", 20, "#D3E4F4")
    text(d, (108, 682), "Izoh:  Release APK va 4 ta ekran rasmi biriktirilgan.", 19, "#98B4CC")

    # Inline buttons grid
    btn_rows = [
        [("APK yuklash", "#1D4D63", "#84EFE2"), ("Gallery (4)", "#1D4D63", "#84EFE2")],
        [("Video preview", "#1D4D63", "#84EFE2"), ("GitHub", "#1A3A54", "#C7E3FA")],
        [("Live Demo", "#1A3A54", "#C7E3FA"), ("Tahrirlash", "#1A3A54", "#C7E3FA")],
        [("O‘chirish", "#4A2332", "#FFB4C2"), ("Orqaga", "#1A3A54", "#C7E3FA")],
    ]
    for r_i, pair in enumerate(btn_rows):
        y0 = 762 + r_i * 64
        for c_i, (label, bg, fg) in enumerate(pair):
            x0 = 78 + c_i * 450
            x1 = x0 + 434
            rounded(d, (x0, y0, x1, y0 + 52), bg, 14, "#31577A", width=1)
            bbox = d.textbbox((0, 0), label, font=font(21, True))
            tw = bbox[2] - bbox[0]
            text(d, (x0 + (434 - tw) // 2, y0 + 13), label, 21, fg, True)

    text(d, (78, 1028), "NAMUNA  •  Haqiqiy foydalanuvchi yoki maxfiy token ma’lumoti ishlatilmagan", 16, "#8BA3B9")
    im.save(ASSETS / "project-card-demo.png", optimize=True)


def build_workflow_diagram() -> None:
    im = Image.new("RGB", (1440, 760), "#071322")
    d = ImageDraw.Draw(im)
    for x in range(0, 1440, 48):
        d.line((x, 0, x, 760), fill="#0C1C2E")
    for y in range(0, 760, 48):
        d.line((0, y, 1440, y), fill="#0C1C2E")

    text(d, (64, 48), "ARXITEKTURA VA 11 BOSQICHLI FSM OQIMI", 24, "#52D9CB", True)
    text(d, (64, 88), "Yengil SQLite baza + Telegram bulutidagi media file_id bog‘lanishi", 22, "#9FB3C7")

    # Top row: Architecture boxes
    arch = [
        ("Telegram Admin", "ADMIN_IDS tekshiruvi\n/start  •  /id  •  /help\nInline menyu boshqaruvi", "#102840"),
        ("aiogram 3 + FSM", "handlers/  •  keyboards/\nservices/  •  states/\nURL va HTML validatsiya", "#113144"),
        ("SQLite + file_id", "projects & project_images\nKaskad o‘chirish (FK ON)\nDiskda ortiqcha joy olmaydi", "#102840"),
    ]
    for i, (title, desc, bg) in enumerate(arch):
        x = 64 + i * 452
        rounded(d, (x, 152, x + 412, 344), bg, 22, "#2A5470")
        text(d, (x + 26, 178), title, 28, "#70E5DB", True)
        for j, line in enumerate(desc.split("\n")):
            text(d, (x + 26, 228 + j * 32), line, 20, "#D6E6F5")
        if i < 2:
            d.line((x + 418, 248, x + 446, 248), fill="#52D9CB", width=3)
            d.polygon([(x + 446, 248), (x + 437, 241), (x + 437, 255)], fill="#52D9CB")

    # Bottom panel: 11-step FSM flow
    rounded(d, (64, 386, 1376, 678), "#0E1F33", 24, "#24425D")
    text(d, (96, 412), "Yangi loyiha qo‘shish bosqichlari (FSM):", 24, "#E9F3FF", True)

    fsm_steps = [
        "1. Nomi", "2. Kategoriya", "3. Tavsif", "4. APK fayl",
        "5. Rasmlar", "6. Video", "7. GitHub link", "8. Demo link",
        "9. Versiya", "10. Holat", "11. Izoh", "Tasdiqlash",
    ]
    for idx, label in enumerate(fsm_steps):
        col = idx % 4
        row = idx // 4
        bx = 96 + col * 314
        by = 466 + row * 66
        is_last = idx == len(fsm_steps) - 1
        bg = "#134B54" if is_last else "#162C44"
        outline = "#52D9CB" if is_last else "#2B4A68"
        fg = "#8BF4E7" if is_last else "#D8E8F8"
        rounded(d, (bx, by, bx + 286, by + 48), bg, 14, outline, width=2)
        text(d, (bx + 20, by + 12), label, 20, fg, True)

    text(d, (64, 706), "Filterlar: Kategoriya  •  Holat  •  Qidiruv  •  Rasmlar albomi  •  Videolar  •  APK fayllar", 20, "#8BA3B9")
    im.save(ASSETS / "workflow-architecture.png", optimize=True)


if __name__ == "__main__":
    build_banner()
    build_project_card_demo()
    build_workflow_diagram()
    print("README visuals generated in", ASSETS)
