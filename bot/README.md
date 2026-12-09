# Oka-uka AI xizmatlar boti

Mijoz xizmat tanlaydi (video uslubini o'zgartirish, reklama video, ovozlashtirish, Shorts montaji),
material + to'lov chekini yuboradi; admin tasdiqlaydi va tayyor faylni bot orqali qaytaradi.
"AI dasturlar" bo'limida faqat RASMIY hamkor havolalari (umumiy akkaunt sotilmaydi).

## Ishga tushirish
1. Telegram'da @BotFather → /newbot → token oling.
2. `cp .env.example .env` va BOT_TOKEN, ADMIN_IDS (@userinfobot dan), CARD_NUMBER ni yozing.
3. `pip install -r requirements.txt`
4. `python main.py`

Narx va xizmatlar: `catalog.py`. Admin buyruqlari: /queue.
