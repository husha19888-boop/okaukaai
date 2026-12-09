import time

from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

import db
from catalog import SERVICES
from config import ADMIN_IDS
from states import Deliver

router = Router()
router.message.filter(F.from_user.id.in_(ADMIN_IDS))
router.callback_query.filter(F.from_user.id.in_(ADMIN_IDS))


@router.callback_query(F.data.startswith("adm:"))
async def admin_action(cb: CallbackQuery, state: FSMContext, bot: Bot):
    _, act, oid = cb.data.split(":")
    oid = int(oid)
    order = await db.get(oid)
    if not order:
        return await cb.answer("Buyurtma topilmadi", show_alert=True)
    if act == "ok":
        await db.set_status(oid, "in_work")
        await bot.send_message(order["user_id"], f"✅ #{oid}: to'lov tasdiqlandi. Tayyorlanmoqda…")
        ref = await db.reward_referrer(order["user_id"])
        if ref:
            try:
                await bot.send_message(ref, "🎟 Do'stingiz buyurtma berdi — sizga keyingi buyurtmaga 20% chegirma kuponi qo'shildi!")
            except Exception:
                pass
        await cb.answer("Tasdiqlandi")
    elif act == "no":
        await db.set_status(oid, "rejected")
        await bot.send_message(order["user_id"], f"❌ #{oid}: to'lov topilmadi. Savol bo'lsa, shu yerga yozing.")
        await cb.answer("Rad etildi")
    elif act == "dl":
        await state.set_state(Deliver.result)
        await state.update_data(order_id=oid)
        await cb.message.answer(f"#{oid} uchun tayyor faylni (video/audio/hujjat) yuboring.")
        await cb.answer()


@router.message(Deliver.result, F.video | F.audio | F.document | F.voice)
async def deliver(msg: Message, state: FSMContext, bot: Bot):
    oid = (await state.get_data())["order_id"]
    order = await db.get(oid)
    await state.clear()
    caption = f"🎉 Buyurtma #{oid} tayyor! Oka-uka AI'ni tanlaganingiz uchun rahmat."
    await bot.copy_message(order["user_id"], msg.chat.id, msg.message_id, caption=caption)
    await db.set_status(oid, "done")
    await msg.answer(f"#{oid} mijozga yuborildi ✅")


@router.message(Command("queue"))
async def queue(msg: Message):
    rows = await db.queue()
    if not rows:
        return await msg.answer("Navbat bo'sh.")
    await msg.answer("\n".join(
        f"#{r['id']} {SERVICES[r['service']][0]} | {r['status']} | {r['price']} so'm" for r in rows))


@router.message(Command("stat"))
async def stat(msg: Message):
    s = await db.stats()
    await msg.answer(f"👤 Foydalanuvchilar: {s['users']} (taklif orqali: {s['ref_users']})\n"
                     f"🎁 Bepul sinovlar: {s['trials']}\n📦 Buyurtmalar: {s['orders']}")


@router.message(Command("holat"))
async def holat(msg: Message):
    """Botning jonli holati: ishlash muddati, rasm tiniqlashtirgich, bloklanganlar."""
    started = await db.get_setting("started_at", "")
    up = ""
    if started.isdigit():
        secs = int(time.time()) - int(started)
        h, rem = divmod(secs, 3600)
        m, _ = divmod(rem, 60)
        up = f"{h} soat {m} daqiqa"
    enh_today = await db.enh_today_total()
    enh_all = await db.enh_total()
    blocked = await db.blocked_count()
    await msg.answer(
        "🟢 <b>Bot ishlab turibdi</b>\n"
        f"⏱ Ishlash muddati: {up or 'noma’lum'}\n"
        f"✨ Bugun tiniqlangan rasmlar: {enh_today}\n"
        f"✨ Jami tiniqlangan: {enh_all}\n"
        f"🚫 Bloklanganlar: {blocked}")


@router.message(Command("karta"))
async def set_card(msg: Message):
    parts = (msg.text or "").split()[1:]
    digits = "".join(p for p in parts if p.isdigit())
    name = " ".join(p for p in parts if not p.isdigit())
    if len(digits) != 16 or not name:
        return await msg.answer("Yozish tartibi:\n<code>/karta 8600 1234 5678 9012 Ism Familiya</code>")
    card = " ".join(digits[i:i + 4] for i in range(0, 16, 4))
    await db.set_setting("card_number", card)
    await db.set_setting("card_owner", name)
    await msg.answer(f"✅ To'lov kartasi saqlandi:\n<code>{card}</code>\n{name}\n\nMijozlar endi shu kartani ko'radi.")
