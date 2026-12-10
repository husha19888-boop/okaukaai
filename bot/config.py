import os
from dotenv import load_dotenv

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN", "") or os.getenv("TELEGRAM_BOT_TOKEN", "")
ADMIN_IDS = {int(x) for x in os.getenv("ADMIN_IDS", "").replace(" ", "").split(",") if x}
CARD_NUMBER = os.getenv("CARD_NUMBER", "")
CARD_OWNER = os.getenv("CARD_OWNER", "")
# Ovoz ilovasi obunasi: narx (so'm) va muddat (kun). Env orqali o'zgartirsa bo'ladi.
OBUNA_NARX = int(os.getenv("OBUNA_NARX", "50000"))
OBUNA_KUN = int(os.getenv("OBUNA_KUN", "30"))
DB_PATH = os.getenv("DB_PATH", "orders.db")

# Majburiy obuna kanali — zaxira qiymatlar (baza bo'sh bo'lsa ishlatiladi).
# Ochiq kanal, maxfiy emas. Env orqali almashtirsa bo'ladi.
CHANNEL_ID = os.getenv("CHANNEL_ID", "") or "-1006033289032"
CHANNEL_USERNAME = os.getenv("CHANNEL_USERNAME", "") or "okauka_ai_kanal"
CHANNEL_TITLE = os.getenv("CHANNEL_TITLE", "") or "Oka_uka ai"

# Ovoz ilovasi (bulut akkaunt) serveri — qurilma juftlash kodi shu yerdan olinadi.
# OVOZ_API_URL bo'sh bo'lsa, "Qurilma ulash" tugmasi "tez kunda" deydi.
OVOZ_API_URL = os.getenv("OVOZ_API_URL", "").rstrip("/")
PAIR_ADMIN_TOKEN = os.getenv("PAIR_ADMIN_TOKEN", "")
# Ilovaning ochiladigan manzili (foydalanuvchiga ko'rsatiladi).
OVOZ_APP_URL = os.getenv("OVOZ_APP_URL", "") or (OVOZ_API_URL + "/hisob" if OVOZ_API_URL else "")
