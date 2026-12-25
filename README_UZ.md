# Dava Portfolio Bot

> [🇬🇧 English (README.md)](README.md) | 🇺🇿 O‘zbekcha

**Python + aiogram 3 + SQLite asosida yozilgan shaxsiy Telegram portfolio boshqaruv boti.** Barcha loyihalaringiz — APK fayllar, ekran rasmlari albomi, video preview, GitHub/Demo havolalar, versiya va holatlarni bitta tartibli joyda saqlang va boshqaring.

![Dava Portfolio Bot umumiy ko‘rinishi](assets/banner.png)

## Asosiy imkoniyatlar

- **Faqat admin uchun yopiq boshqaruv** — botdan faqat `.env` faylidagi `ADMIN_IDS` ro‘yxatidagi foydalanuvchilar foydalana oladi.
- **11 bosqichli FSM orqali loyiha qo‘shish** — nomi, kategoriya, tavsif, APK, ko‘p rasmli galereya, video, GitHub link, Demo link, versiya, holat va izoh.
- **Telegram `file_id` asosida yengil saqlash** — katta APK, rasm va videolar server/kompyuter diskini to‘ldirmaydi, ularning `file_id` bog‘lanishi SQLite bazasida saqlanadi.
- **Chiroyli loyiha kartasi** — bir bosishda `APK`, `Gallery`, `Video`, `GitHub`, `Demo`, `Edit` va `Delete` tugmalari.
- **Avtomatik 10 talik rasm galereyasi** — ko‘p rasm yuklanganda Telegram chekloviga moslab 10 tadan albom qilib yuboradi.
- **Qidiruv va filterlar** — kategoriya, holat, kalit so‘z, shuningdek faqat rasmli, videoli yoki APK bor loyihalar bo‘yicha ajratish.
- **Tahrirlash va kaskad o‘chirish** — istalgan maydonni yangilash, yangi rasm qo‘shish; loyiha o‘chirilganda unga bog‘langan rasm yozuvlari ham bazadan toza o‘chiriladi.

![Loyiha kartasi namuna ko‘rinishi](assets/project-card-demo.png)

*Yuqoridagi rasm interfeys tuzilishini tushuntiruvchi namuna bo‘lib, haqiqiy akkaunt skrinshoti emas.*

## Arxitektura va ishlash oqimi

![Arxitektura va FSM oqimi](assets/workflow-architecture.png)

## Tez ishga tushirish

Talablar: **Python 3.10+**, internet va [@BotFather](https://t.me/BotFather) orqali olingan bot tokeni.

### 1. O‘rnatish (Linux / macOS)

```bash
git clone https://github.com/Muqimovdavronbek/dava-portfolio-bot.git
cd dava-portfolio-bot
bash install.sh
```

Agar `venv` xatosi chiqsa (Ubuntu / Debian / Kali):

```bash
sudo apt install python3-venv
bash install.sh
```

### 2. `.env` faylini sozlash

`install.sh` avtomatik `.env` yaratadi (yoki qo‘lda `cp .env.example .env` qiling). Ichiga token va Telegram ID’ingizni yozing:

```env
BOT_TOKEN=1234567890:ABCDEF_YOUR_BOT_TOKEN
ADMIN_IDS=123456789
DB_PATH=data/portfolio.db
```

Bir nechta admin qo‘shish uchun vergul bilan yozing:

```env
ADMIN_IDS=123456789,987654321
```

> Telegram ID’ingizni bilish uchun botni yoqib `/id` buyrug‘ini yuborishingiz mumkin (`/start` admin bo‘lmaganlar uchun yopiq).

### 3. Botni ishga tushirish

```bash
bash start.sh
```

### Windows (PowerShell)

```powershell
git clone https://github.com/Muqimovdavronbek/dava-portfolio-bot.git
cd dava-portfolio-bot
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python bot.py
```

## Buyruqlar va bo‘limlar

| Buyruq / Tugma | Vazifasi |
| --- | --- |
| `/start` | Bosh menyu va umumiy statistika (faqat admin) |
| `/help` | Qisqa foydalanish qo‘llanmasi (faqat admin) |
| `/id` | Foydalanuvchining Telegram ID raqamini ko‘rsatish |
| `➕ Yangi loyiha qo‘shish` | 11 bosqichli loyiha qo‘shish ustasini boshlash |
| `📂 Loyihalar ro‘yxati` | Sahifalangan ro‘yxat, kategoriya va holat filterlari |
| `🔍 Loyiha qidirish` | Nom, kategoriya va tavsif bo‘yicha qidirish |
| `🖼 Rasmlar albomlari` / `🎬 Videolar` / `📦 APK fayllar` | Media turi bo‘yicha tezkor ajratish |
| `⚙️ Admin panel` | Admin ID’lar va baza statistikasi |

## SQLite bazani tekshirish

Bot birinchi marta ishga tushganda `data/portfolio.db` avtomatik yaratiladi:

```bash
sqlite3 data/portfolio.db
.tables
SELECT id, name, category, status, version, created_at FROM projects;
SELECT project_id, file_id, sort_order FROM project_images;
.exit
```

## 24/7 Serverga (Cloud) joylash

Kompyuterni ochiq qoldirmasdan botni 24/7 ishlatish uchun loyihaga `Dockerfile`, `railway.toml`, `fly.toml`, `render.yaml` va avtomatik `/health` tekshiruvi qo‘shilgan.

To‘liq bosqichma-bosqich yo‘riqnoma: [DEPLOY_UZ.md](DEPLOY_UZ.md)

## Testlarni ishga tushirish

```bash
python3 -m unittest discover -s tests -v
```

## Xavfsizlik eslatmasi

- `.env` va `data/portfolio.db` fayllarini hech qachon GitHub yoki ochiq joyga yuklamang (`.gitignore` orqali bloklangan).
- Token oshkor bo‘lib qolsa, `@BotFather` orqali darhol yangilang.

---

Muallif: **Davronbek Muqimov (Dava Developer)** · MIT litsenziyasi.
