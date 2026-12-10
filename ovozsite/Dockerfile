# OKA-UKA AI — Ovoz ilovasi serveri (matn->ovoz + bulut akkaunt API).
# MUSTAQIL: qurilish konteksti = ovozsite/ (Railway Root Directory = ovozsite).
# tools/ ovozsite ichida bo'lgani uchun ildizga bog'liq emas.
#   docker build -f Dockerfile -t ovoz ovozsite/
FROM python:3.13-slim

# ffmpeg — TTS masteringi va tezlik (atempo) uchun; bash+curl — muxlisa_tts.sh zaxirasi uchun.
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg bash curl ca-certificates \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
# Kontekst = ovozsite/, shuning uchun hamma narsa (server.py, account.py,
# index.html, hisob.html, brauzer.html, assets/, tools/) shu yerga ko'chiriladi.
COPY . /app

ENV PYTHONUNBUFFERED=1
# Akkaunt bazasi doimiy volume'da saqlanadi (Railway'da /data volume ulanadi;
# Railway Dockerfile ichidagi VOLUME buyrug'ini qo'llamaydi — o'z volume tizimi bor).
ENV ACCOUNT_DB=/data/account.db

# Kerakli maxfiy muhit o'zgaruvchilari (host dashboard'ida beriladi, .env EMAS):
#   VIBI_API_KEY      — Vibi (ElevenLabs proksi) kaliti  [ASOSIY TTS]
#   MUXLISA_API_KEY   — Muxlisa kaliti (zaxira TTS, ixtiyoriy)
#   PAIR_ADMIN_TOKEN  — bot kod so'rashi uchun ichki token
#   PORT              — host beradi (Railway avtomatik)

EXPOSE 8787
CMD ["python", "server.py"]
