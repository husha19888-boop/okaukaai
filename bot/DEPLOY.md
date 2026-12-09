# @okauka_ai_bot — doimiy (24/7) ishga tushirish

## Nega bot o'lib qoladi?
Hozir bot **bulutli Claude Code konteynerida** ishlaydi. Bu konteyner **vaqtinchalik**:
harakatsizlikdan keyin yoki tizim yangilanganda butunlay tozalanadi va qaytadan yaratiladi.
Shunda botning fon jarayoni `SIGTERM` olib o'ladi (bu botning xatosi emas).
Soatlik avtomatik tiklash bor, lekin bu "plastyr" — ~1 soatgacha ishlamay turishi mumkin.

**Barqaror yechim:** botni doimiy (har doim yoniq) hostda ishga tushirish. Quyida 3 yo'l.

Kerakli muhit o'zgaruvchilari (hamma yo'lda bir xil):
```
BOT_TOKEN=<@BotFather bergan token>
ADMIN_IDS=<admin user_id, vergul bilan>
CARD_NUMBER=<karta raqami>
CARD_OWNER=<karta egasi>
DB_PATH=/data/orders.db
```
> Token va kartani hech qachon GitHub'ga qo'ymang — faqat host "Variables/Secrets" bo'limiga.

---

## A-yo'l: O'z kompyuteringizda (bepul, kompyuter yoniq tursa)
Eng oddiy va bepul — agar uyda/ishda har doim yoniq turadigan kompyuter bo'lsa.

Docker bilan:
```bash
git clone https://github.com/husha19888-boop/okaukaai
cd okaukaai/bot
docker build -t okauka-bot .
docker run -d --name okauka-bot --restart unless-stopped \
  -e BOT_TOKEN=... -e ADMIN_IDS=... -e CARD_NUMBER=... -e CARD_OWNER=... \
  -v okauka-data:/data okauka-bot
```
`--restart unless-stopped` — kompyuter qayta yoqilsa ham bot o'zi ishga tushadi.

Dockersiz (Python 3.13):
```bash
cd okaukaai/bot
python -m venv venv && . venv/bin/activate
pip install -r requirements.txt
# .env faylini to'ldiring, keyin:
python main.py
```

---

## B-yo'l: Railway (bepul tarif, GitHub orqali)
1. railway.app ga GitHub bilan kiring.
2. **New Project → Deploy from GitHub repo → husha19888-boop/okaukaai**.
3. Root directory: `bot`. Railway `Dockerfile`ni avtomatik topadi.
4. **Variables** bo'limiga yuqoridagi o'zgaruvchilarni qo'shing.
5. **Volume** qo'shing, mount path `/data` (baza saqlanishi uchun).
6. Deploy. Bot "worker" sifatida 24/7 ishlaydi.

## C-yo'l: Render (bepul "Background Worker")
1. render.com ga kiring → **New → Background Worker → repo'ni ulang**.
2. Root directory: `bot`, Environment: **Docker**.
3. **Environment** bo'limiga o'zgaruvchilarni qo'shing.
4. **Disk** qo'shing, mount `/data` (baza uchun).
5. Create.

---

## Muhim: video-vazifalarni bajarish qismi
Botning **suhbat qismi** (menyu, buyurtma, bepul ovoz sinovi) yuqoridagi hostda 24/7 ishlaydi —
foydalanuvchilar hech qachon "o'lik bot"ni ko'rmaydi.

Lekin **video tayyorlash** (navbatdagi vazifani bajarish) video asboblariga (montaj, TTS, Windsor)
bog'liq — ular shu Claude sessiyasida turadi. Shuning uchun video-vazifalar shu sessiya faol
bo'lganda bajariladi. Tashqi bot buyurtma/xabarni qabul qiladi, admprobka xabar yuboradi;
videoni Claude tomoni tayyorlaydi.
