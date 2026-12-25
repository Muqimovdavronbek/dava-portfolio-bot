#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3.10+ kerak: sudo apt install python3 python3-venv"
  exit 1
fi

python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' || {
  echo "Python 3.10 yoki undan yangi versiya talab qilinadi."
  exit 1
}

if [[ ! -x .venv/bin/python ]]; then
  python3 -m venv .venv || {
    echo "Virtual muhit yaratish uchun: sudo apt install python3-venv"
    exit 1
  }
fi

.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

if [[ ! -f .env ]]; then
  cp .env.example .env
  echo ""
  echo ".env fayli yaratildi. Ishga tushirishdan oldin BOT_TOKEN va ADMIN_IDS qiymatlarini kiriting:"
  echo "  nano .env"
  echo "So‘ngra ishga tushiring: bash start.sh"
else
  echo "O‘rnatish yakunlandi. Ishga tushirish uchun: bash start.sh"
fi
