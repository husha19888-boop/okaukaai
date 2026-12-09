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

## O'sish funksiyalari (2026-12-09)
- 🎁 **Bepul ovoz sinovi**: har bir foydalanuvchiga 1 marta, ≤200 belgi, kuniga ko'pi bilan 40 ta (`handlers/growth.py`, `tools/tts.sh` — Vibi Davronbek ovozi).
- 👥 **Referal**: `https://t.me/okauka_ai_bot?start=ref_<user_id>`. Yangi kelgan — 20% kupon; u birinchi buyurtmasi tasdiqlanganda taklif qilganga ham 20% kupon. Kupon keyingi buyurtmada avtomatik qo'llanadi.
- Manba belgisi: `?start=ig`, `?start=yt`, `?start=tg` — bot.log'da `src=` sifatida ko'rinadi.
- Admin: `/stat` — foydalanuvchilar, sinovlar, buyurtmalar.
