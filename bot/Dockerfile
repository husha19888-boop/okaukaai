FROM python:3.13-slim

WORKDIR /app

# Tizim kutubxonalari (aiohttp/ssl uchun yetarli)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Ma'lumotlar bazasi uchun doimiy jild (host volume ulansa — saqlanadi)
ENV DB_PATH=/data/orders.db
VOLUME ["/data"]

# BOT_TOKEN, ADMIN_IDS, CARD_NUMBER, CARD_OWNER — host muhit o'zgaruvchilaridan beriladi (.env fayl EMAS)
CMD ["python", "main.py"]
