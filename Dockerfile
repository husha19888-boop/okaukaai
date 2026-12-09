FROM python:3.13-slim

WORKDIR /app

# Tizim kutubxonalari (aiohttp/ssl uchun yetarli)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates libgomp1 libglib2.0-0 \
 && rm -rf /var/lib/apt/lists/*

# Faqat bot papkasini quramiz (ildizdan)
COPY bot/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY bot/ .

# Ma'lumotlar bazasi uchun jild (Railway volume'ni o'zi ulaydi; VOLUME ko'rsatma shart emas)
RUN mkdir -p /data
ENV DB_PATH=/data/orders.db

# BOT_TOKEN, ADMIN_IDS — host muhit o'zgaruvchilaridan
CMD ["python", "main.py"]
