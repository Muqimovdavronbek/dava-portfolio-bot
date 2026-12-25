#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

if [[ ! -x .venv/bin/python ]]; then
  echo "Avval o‘rnatishni bajaring: bash install.sh"
  exit 1
fi

if [[ ! -f .env ]]; then
  echo ".env fayli topilmadi. .env.example dan nusxa olib BOT_TOKEN va ADMIN_IDS kiriting."
  exit 1
fi

exec .venv/bin/python bot.py
