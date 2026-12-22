"""🕌 Namoz Vaqtlari ilovasini (Android APK) bot va alohida kanal orqali tarqatish.

APK faylini serverga qo'ymaymiz: admin uni botga bir marta yuboradi, Telegram file_id saqlanadi
va har bir foydalanuvchiga shu file_id orqali bir zumda yuboriladi.

Admin buyruqlari:
  APK faylini botga yuborib, izohiga /namoz_apk yozing  — yangi versiyani saqlaydi
  /namoz_kanal @username                                  — ilova kanalini ulaydi
  /namoz_post                                             — kanalga APK bilan e'lon joylaydi
  /namoz_stat                                             — nechta odam yuklab oldi
Havola (Instagram, reklama uchun): https://t.me/<bot>?start=namoz
"""
import logging

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

import db
from config import ADMIN_IDS
from ui import show

router = Router()

ABOUT = (
    "🕌 <b>Namoz Vaqtlari</b> — bepul ilova\n\n"
    "• Qayerda bo'lsangiz ham vaqtlar <b>o'zi moslashadi</b> — har davlatning rasmiy "
    "diniy idorasi usulida (O'zbekiston, Rossiya, Turkiya va boshqa 23 usul)\n"
    "• Keyingi namozgacha qolgan vaqt va eslatmalar 🔔\n"
    "• Qibla kompasi 🧭, tasbeh 📿, namoz kundaligi 📖\n"
    "• 🛡️ «Toza internet» — 18+ saytlarni yopish\n"
    "• 12 til: o'zbek, rus, ingliz, turk, qozoq, qirg'iz, tojik, arab va boshqalar\n"
    "• Internetsiz ishlaydi, ma'lumotlaringiz telefoningizdan chiqmaydi\n\n"
    "📲 Hozircha <b>Android</b> uchun. iPhone versiyasi tez orada."
)

INSTALL = (
    "📖 <b>Qanday o'rnatiladi</b>\n\n"
    "1. «📲 Yuklab olish» tugmasini bosing — fayl keladi.\n"
    "2. Faylni bosing → «O'rnatish».\n"
    "3. Telefon «Noma'lum manbalar»dan ruxsat so'rasa → <b>Ruxsat berish</b>.\n"
    "4. Google Play Protect ogohlantirsa → «Baribir o'rnatish».\n"
    "   (Ilova hali Play Market'da emas, shuning uchun shunday so'raydi.)\n"
    "5. Ilovani oching → tilni tanlang → joylashuvga ruxsat bering. Tayyor! ✅"
)

CAPTION = (
    "🕌 <b>Namoz Vaqtlari</b> — Android uchun\n\n"
    "Faylni bosing → «O'rnatish». Ruxsat so'rasa — «Ruxsat berish».\n"
    "Do'stlaringizga ham ulashing 🤲"
)


def namoz_menu(channel: str = ""):
    b = InlineKeyboardBuilder()
    b.button(text="📲 Yuklab olish (Android)", callback_data="namoz_apk")
    b.button(text="📖 Qanday o'rnatiladi", callback_data="namoz_install")
    if channel:
        b.button(text="📢 Ilova kanali", url=f"https://t.me/{channel}")
    b.button(text="⬅️ Bosh menyu", callback_data="home")
    b.adjust(1)
    return b.as_markup()


async def _channel() -> str:
    return (await db.get_setting("namoz_channel")).lstrip("@")


async def send_card(msg: Message):
    await msg.answer(ABOUT, reply_markup=namoz_menu(await _channel()))


# Deep link: t.me/<bot>?start=namoz — Instagram/reklamadan kelganlar to'g'ri shu bo'limga tushadi.
@router.message(CommandStart(deep_link=True, magic=F.args == "namoz"))
async def start_namoz(msg: Message):
    await db.register_user(msg.from_user.id, msg.from_user.username, None)
    logging.info("START user_id=%s username=%s src=namoz", msg.from_user.id, msg.from_user.username)
    await send_card(msg)


@router.message(Command("namoz"))
async def cmd_namoz(msg: Message):
    await send_card(msg)


@router.callback_query(F.data == "namoz")
async def cb_namoz(cb: CallbackQuery):
    await show(cb, ABOUT, reply_markup=namoz_menu(await _channel()))
    await cb.answer()


@router.callback_query(F.data == "namoz_install")
async def cb_install(cb: CallbackQuery):
    await show(cb, INSTALL, reply_markup=namoz_menu(await _channel()))
    await cb.answer()


@router.callback_query(F.data == "namoz_apk")
async def cb_apk(cb: CallbackQuery):
    file_id = await db.get_setting("namoz_apk_id")
    if not file_id:
        await cb.answer("Fayl tez orada qo'shiladi. Kanalni kuzatib boring!", show_alert=True)
        return
    await cb.answer("Yuborilmoqda...")
    await cb.message.answer_document(file_id, caption=CAPTION)
    n = int(await db.get_setting("namoz_downloads", "0") or 0) + 1
    await db.set_setting("namoz_downloads", str(n))
    logging.info("NAMOZ_APK user_id=%s total=%s", cb.from_user.id, n)


# ---------- admin ----------
admin = F.from_user.id.in_(ADMIN_IDS)


@router.message(admin, F.document, F.caption.startswith("/namoz_apk"))
async def set_apk(msg: Message):
    doc = msg.document
    if not (doc.file_name or "").lower().endswith(".apk"):
        await msg.answer("Bu .apk fayl emas.")
        return
    await db.set_setting("namoz_apk_id", doc.file_id)
    await db.set_setting("namoz_apk_name", doc.file_name or "")
    await msg.answer(f"✅ APK saqlandi: <b>{doc.file_name}</b> ({doc.file_size // 1_000_000} MB).\n"
                     "Endi «📲 Yuklab olish» shu faylni yuboradi.")


@router.message(admin, Command("namoz_kanal"))
async def set_channel(msg: Message, command: CommandObject):
    name = (command.args or "").strip().lstrip("@").replace("https://t.me/", "")
    if not name:
        await msg.answer("Yozing: /namoz_kanal @kanal_username")
        return
    await db.set_setting("namoz_channel", name)
    await msg.answer(f"✅ Ilova kanali: @{name}\n"
                     "Endi botni shu kanalga admin qiling («Публикация сообщений» yoqilgan bo'lsin), "
                     "keyin /namoz_post yuboring.")


@router.message(admin, Command("namoz_post"))
async def post_to_channel(msg: Message, bot: Bot):
    ch, file_id = await _channel(), await db.get_setting("namoz_apk_id")
    if not ch or not file_id:
        await msg.answer("Avval APK (/namoz_apk) va kanal (/namoz_kanal) ni ulang.")
        return
    me = await bot.get_me()
    try:
        await bot.send_message(f"@{ch}", ABOUT.replace("📲 Hozircha", "👇 Pastdagi faylni bosib o'rnating.\n📲 Hozircha")
                               + f"\n\n🤖 Bot: @{me.username}")
        sent = await bot.send_document(f"@{ch}", file_id, caption=CAPTION)
        await bot.send_message(f"@{ch}", INSTALL.replace("«📲 Yuklab olish» tugmasini bosing — fayl keladi",
                                                         "Yuqoridagi faylni bosing"))
        try:
            await bot.pin_chat_message(f"@{ch}", sent.message_id, disable_notification=True)
        except Exception:
            pass
        await msg.answer(f"✅ @{ch} kanaliga joylandi va fayl qadab qo'yildi.")
    except Exception as e:
        await msg.answer(f"❌ Kanalga yozib bo'lmadi: {e}\nBot kanalda admin va post yozish ruxsati borligini tekshiring.")


@router.message(admin, Command("namoz_stat"))
async def stat(msg: Message):
    n = await db.get_setting("namoz_downloads", "0")
    name = await db.get_setting("namoz_apk_name", "—")
    await msg.answer(f"🕌 Namoz Vaqtlari\nAPK: {name}\nYuklab olishlar: <b>{n}</b>\nKanal: @{await _channel() or '—'}")
