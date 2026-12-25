# Dava Portfolio Bot — 24/7 Serverga Joylash Qo‘llanmasi

Ushbu loyiha kompyuterni ochiq qoldirmasdan **24/7 ishlashi** uchun tayyor `Dockerfile`, `railway.toml`, `fly.toml`, `render.yaml` va avtomatik HTTP health-check (`PORT` berilganda) bilan jihozlangan.

---

## Qaysi platformani tanlash kerak?

| Platforma | 24/7 uyqusiz | SQLite baza saqlanadimi? | Narxi |
| --- | --- | --- | --- |
| **Railway** *(tavsiya)* | Ha | **Ha** (Volume `/app/data` bilan) | Bepul sinov krediti, so‘ng ~$1–$5/oy |
| **Fly.io** | Ha | **Ha** (Volume `/app/data` bilan) | Karta ulash kerak (~$0–$2/oy) |
| **Render (Free)** | Faqat ping bilan | **Yo‘q** (Free tarifda restartda baza o‘chadi) | Bepul (karta shart emas) |

> **Muhim:** Bot ma’lumotlarni `SQLite` (`portfolio.db`) faylida saqlaydi. Shuning uchun **doimiy disk (Volume)** qo‘llab-quvvatlaydigan **Railway** yoki **Fly.io** tavsiya etiladi.

---

## 1-variant: Railway (Eng oson — 2 daqiqa, kod yozmasdan)

1. [railway.app](https://railway.app) saytiga GitHub akkauntingiz bilan kiring.
2. **New Project → Deploy from GitHub Repo** ni tanlang va `Muqimovdavronbek/dava-portfolio-bot` reposini ulang.
   - Railway avtomatik `railway.toml` va `Dockerfile` ni o‘qiydi.
3. **Doimiy baza (Volume) qo‘shing** *(baza o‘chib ketmasligi uchun juda muhim)*:
   - Servis ustiga bosing → **Volumes** (yoki `Ctrl+K` → **Add Volume**).
   - Mount Path sifatida aynan shuni yozing: `/app/data`
4. **Variables** bo‘limiga kiring va quyidagi 3 ta o‘zgaruvchini qo‘shing:
   - `BOT_TOKEN` = BotFather’dan olingan token
   - `ADMIN_IDS` = sizning Telegram ID raqamingiz (masalan: `123456789`)
   - `DB_PATH` = `/app/data/portfolio.db`
5. **Deploy** tugmasini bosing. Logs bo‘limida `Portfolio bot ishga tushdi` yozuvi chiqsa — bot 24/7 ishlayapti!

---

## 2-variant: Fly.io (Eng tejamkor 24/7 + doimiy Volume)

Terminalda Fly CLI o‘rnating va kiring:

```bash
curl -L https://fly.io/install.sh | sh
fly auth login
```

Loyiha papkasida:

```bash
cd dava-portfolio-bot
fly apps create dava-portfolio-bot
fly volumes create portfolio_data --region fra --size 1
fly secrets set BOT_TOKEN="SIZNING_BOT_TOKEN" ADMIN_IDS="SIZNING_TELEGRAM_ID"
fly deploy
```

Tekshirish:

```bash
fly logs
```

`fly.toml` ichida `min_machines_running = 1` va `/app/data` volume oldindan sozlangan — bot hech qachon uxlamaydi va baza saqlanib qoladi.

---

## 3-variant: Render (Bepul sinab ko‘rish uchun)

1. [render.com](https://render.com) saytiga GitHub bilan kiring.
2. **New → Blueprint** ni bosing va `Muqimovdavronbek/dava-portfolio-bot` reposini tanlang (`render.yaml` avtomatik topiladi).
3. `BOT_TOKEN` va `ADMIN_IDS` qiymatlarini kiriting va **Apply** bosing.
4. Bot `PORT` orqali `/health` manzilida avtomatik `200 OK` qaytaradi.
5. Free servis 15 daqiqada uxlab qolmasligi uchun [uptimerobot.com](https://uptimerobot.com) orqali servis URL’ingizning `/health` manzilini har 5–10 daqiqada ping qildirib qo‘yishingiz mumkin.

> **Diqqat (Render Free):** Render’ning bepul tarifida doimiy disk (Persistent Disk) yo‘q — servis qayta ishga tushsa `portfolio.db` tozalanadi. Doimiy portfolio uchun Railway yoki Fly.io Volume ishlating.

---

## Xavfsizlik eslatmasi

- **Bir vaqtda ikki joyda yoqmang:** Bot serverda ishlaganda kompyuteringizdagi lokal `bot.py` ni to‘xtating, aks holda Telegram `Conflict: terminated by other getUpdates request` xatosini beradi.
- Tokenni faqat platformaning **Variables / Secrets** bo‘limiga kiriting, hech qachon GitHub kodiga yozmang.
