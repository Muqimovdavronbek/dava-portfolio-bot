# Dava Portfolio Bot

> 🇬🇧 English | [🇺🇿 O‘zbekcha qo‘llanma (README_UZ.md)](README_UZ.md)

**A private Telegram bot built with Python, aiogram 3, and SQLite for storing and managing software projects — APK builds, screenshot galleries, demo videos, GitHub/live links, versions, and release status — all in one structured place.**

![Dava Portfolio Bot overview](assets/banner.png)

## Features

- **Admin-only access control** — strictly restricted to Telegram user IDs configured in `.env` (`ADMIN_IDS`).
- **11-step guided FSM project creation** — collect project name, category, description, APK file, multi-photo gallery, video preview, GitHub URL, live demo URL, version, status, and optional notes.
- **Zero-bloat media storage** — APK builds, photos, and videos are stored via Telegram `file_id` references while metadata lives in lightweight local SQLite (`data/portfolio.db`).
- **Structured project cards** — clean HTML-formatted cards with one-tap inline actions (`APK`, `Gallery`, `Video`, `GitHub`, `Demo`, `Edit`, `Delete`).
- **Automatic album chunking** — sends multi-photo galleries in Telegram-compliant batches of up to 10 photos.
- **Filtering & full-text search** — browse projects by category, status, keyword search, or media type (galleries, videos, APKs) with pagination.
- **Full editing & safe deletion** — update any text field, category, status, APK, video, or append images; deleting a project cascades cleanly to `project_images` via SQLite foreign keys.

![Project card illustration](assets/project-card-demo.png)

*The project card illustration is a labelled demo mockup, not a live Telegram screenshot.*

## Architecture & FSM Flow

![Architecture and FSM workflow](assets/workflow-architecture.png)

```text
dava-portfolio-bot/
├── bot.py                     # Entrypoint, bot & router bootstrap
├── config.py                  # .env loader and strict config validation
├── database.py                # Async SQLite layer (projects & project_images)
├── handlers/
│   ├── common.py              # /start, /help, /id, home menu, global error handler
│   ├── add_project.py         # 11-step FSM project creation flow
│   ├── projects.py            # Pagination, filters, search, media delivery, edit & delete
│   └── admin.py               # Admin panel statistics
├── keyboards/
│   └── inline.py              # Inline keyboard builders
├── models/
│   └── project.py             # Categories, statuses, Project dataclass
├── services/
│   ├── texts.py               # HTML-escaped card and dashboard formatters
│   ├── media.py               # Chunked gallery sender
│   └── validators.py          # URL & semantic version normalizers
├── states/
│   └── project_states.py      # FSM states for add, search, and edit
├── docs/
│   └── make_visuals.py        # Reproducible Pillow artwork generator
├── assets/                    # README banners and diagrams
├── tests/                     # Automated unit & SQLite integration tests
├── install.sh                 # Linux/macOS virtual environment installer
├── start.sh                   # Quick launcher
├── requirements.txt
└── .env.example
```

## Quick Start

Requires **Python 3.10+**, internet access, and a Telegram bot token from [@BotFather](https://t.me/BotFather).

### Linux / macOS

```bash
git clone https://github.com/Muqimovdavronbek/dava-portfolio-bot.git
cd dava-portfolio-bot
bash install.sh
```

Open `.env` and fill in your credentials:

```env
BOT_TOKEN=1234567890:ABCDEF_YOUR_BOT_TOKEN
ADMIN_IDS=123456789
DB_PATH=data/portfolio.db
```

Then start the bot:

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
# Edit .env with your BOT_TOKEN and ADMIN_IDS
python bot.py
```

Multiple admins can be separated with commas:

```env
ADMIN_IDS=123456789,987654321
```

## Commands & Sections

| Command / Button | Description |
| --- | --- |
| `/start` | Open the main dashboard and portfolio statistics (admin only) |
| `/help` | Show quick usage instructions (admin only) |
| `/id` | Display your Telegram numeric user ID |
| `➕ Yangi loyiha qo‘shish` | Start the 11-step project creation wizard |
| `📂 Loyihalar ro‘yxati` | Browse paginated projects with category/status filters |
| `🔍 Loyiha qidirish` | Search across project names, categories, and descriptions |
| `🖼 Rasmlar albomlari` / `🎬 Videolar` / `📦 APK fayllar` | Filter projects that include galleries, videos, or APKs |
| `⚙️ Admin panel` | View configured admin IDs and database counters |

## 24/7 Cloud Deployment

Ready-to-deploy configs are included for **Railway** (`railway.toml`), **Fly.io** (`fly.toml` with persistent `/app/data` volume), **Render** (`render.yaml`), and **Docker** (`Dockerfile`). When the `PORT` environment variable is set, `bot.py` automatically exposes a lightweight HTTP `/health` endpoint alongside aiogram polling.

- Step-by-step cloud setup guide: [DEPLOY_UZ.md](DEPLOY_UZ.md)

## Development & Tests

Run the automated test suite (covers config parsing, URL/version validators, HTML escaping, and async SQLite CRUD + foreign-key cascade deletion):

```bash
python3 -m unittest discover -s tests -v
```

Regenerate README visuals (requires `Pillow`):

```bash
python3 docs/make_visuals.py
```

## Security Notes

- Never commit `.env` or `data/portfolio.db` (both are ignored in `.gitignore`).
- If a bot token is ever exposed, revoke and regenerate it immediately via `@BotFather`.

---

Built by **Davronbek Muqimov (Dava Developer)** · Python · aiogram 3 · aiosqlite · SQLite · MIT License.
