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
