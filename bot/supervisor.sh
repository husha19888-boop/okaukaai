#!/bin/bash
# Oka-uka AI bot supervisori.
# Vazifasi: bot jarayoni qanday sababdan to'xtasa (xato, tarmoq uzilishi) —
# uni DARHOL qayta ishga tushiradi. Konteyner ichidagi nosozliklarni o'zi tuzatadi.
# (Konteyner butunlay yangilansa — buni tashqi soatlik tekshiruv triggeri tiklaydi.)

BOT_DIR="/home/user/okaukaai/bot"
STABLE_VENV="/home/user/botvenv/bin/python"
SCRATCH_VENV="/tmp/claude-0/s/206373103397/scratchpad/botvenv/bin/python"

cd "$BOT_DIR" || exit 1

pick_python() {
  if [ -x "$STABLE_VENV" ]; then echo "$STABLE_VENV"; return; fi
  if [ -x "$SCRATCH_VENV" ]; then echo "$SCRATCH_VENV"; return; fi
  # Hech biri yo'q bo'lsa — barqaror venvni qayta yaratamiz
  python3 -m venv /home/user/botvenv >/dev/null 2>&1
  /home/user/botvenv/bin/pip install -q -r "$BOT_DIR/requirements.txt" >/dev/null 2>&1
  echo "$STABLE_VENV"
}

while true; do
  PY="$(pick_python)"
  if [ ! -x "$PY" ]; then
    echo "$(date -u) SUPERVISOR: python topilmadi, 30s kutyapman" >> bot.log
    sleep 30
    continue
  fi
  echo "$(date -u) SUPERVISOR: bot ishga tushyapti ($PY)" >> bot.log
  "$PY" main.py >> bot.log 2>&1
  echo "$(date -u) SUPERVISOR: bot to'xtadi (kod=$?), 3s dan keyin qayta ishga tushadi" >> bot.log
  sleep 3
done
