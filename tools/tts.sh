#!/usr/bin/env bash
# ASOSIY OVOZ: Vibi (ElevenLabs v4, o'zbekcha). Kredit tugasa yoki xato bo'lsa — Muxlisa (Asomiddin) zaxira.
# Foydalanish: tts.sh matn.txt chiqish.wav      (ovoz: VIBI_VOICE=..., standart Brian)
set -uo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
RAW="$(mktemp --suffix=.wav)"
if python3 "$D/vibi_tts.py" "$1" "$RAW"; then
  bash "$D/master.sh" "$RAW" "$2"; rm -f "$RAW"; echo "tayyor (Vibi): $2"
else
  rc=$?; rm -f "$RAW"
  echo "Vibi ishlamadi (kod $rc) — Muxlisa zaxira ovoziga o'tildi" >&2
  echo "$(date -u +%FT%TZ) $1 vibi_kod=$rc -> muxlisa" >> "$D/tts_fallback.log"
  bash "$D/muxlisa_tts.sh" "$1" "$2" 1
fi
