# OKA-UKA AI — Ovoz ilovasi serveri (matn->ovoz + bulut akkaunt API).
# Qurilish konteksti REPO ILDIZI bo'lishi kerak (tools/ ni ham nusxalaydi).
#   docker build -f ovozsite/Dockerfile -t ovoz .
FROM python:3.13-slim

# ffmpeg — TTS masteringi va tezlik (atempo) uchun; bash — muxlisa_tts.sh uchun.
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg bash ca-certificates \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY ovozsite/ ./ovozsite/
COPY tools/ ./tools/

ENV PYTHONUNBUFFERED=1
# Akkaunt bazasi doimiy volume'da saqlanadi (Railway'da /data ulang).
ENV ACCOUNT_DB=/data/account.db
VOLUME ["/data"]

# Kerakli maxfiy muhit o'zgaruvchilari (host dashboard'ida beriladi, .env EMAS):
#   VIBI_API_KEY      — Vibi (ElevenLabs proksi) kaliti  [ASOSIY TTS]
#   MUXLISA_API_KEY   — Muxlisa kaliti (zaxira TTS, ixtiyoriy)
#   PAIR_ADMIN_TOKEN  — bot kod so'rashi uchun ichki token
#   PORT              — host beradi (Railway avtomatik)

WORKDIR /app/ovozsite
EXPOSE 8787
CMD ["python", "server.py"]
