from aiogram import Router, F, Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

import db
from ui import show
from catalog import SERVICES, STYLES
from config import ADMIN_IDS, CARD_NUMBER, CARD_OWNER
from keyboards import services_menu, styles_menu, cancel_kb, main_menu, admin_order_kb
from states import Order

router = Router()


def fmt(n: int) -> str:
    return f"{n:,}".replace(",", " ")


def initials(name: str) -> str:
    """Karta egasini bosh harflar bilan ko'rsatish: 'Ism Familiya' -> 'I.F'."""
    parts = [p for p in name.replace(".", " ").split() if p]
    return ".".join(p[0].upper() for p in parts) if parts else name


async def final_price(user_id, service):
    """Base price, minus 20% (rounded to 1000 so'm) when the user holds a referral coupon."""
    base = SERVICES[service][1]
    u = await db.user(user_id)
    if u and u["coupons"] > 0:
        return int(round(base * 0.8 / 1000) * 1000), True
    return base, False


@router.callback_query(F.data == "services")
async def services(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await show(cb, "🛒 <b>Xizmatni tanlang:</b>", reply_markup=services_menu())
    await cb.answer()


@router.callback_query(F.data == "cancel")
async def cancel(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await show(cb, "Bekor qilindi.", reply_markup=main_menu())
    await cb.answer()


@router.callback_query(F.data.startswith("svc:"))
async def pick_service(cb: CallbackQuery, state: FSMContext):
    key = cb.data.split(":", 1)[1]
    if key not in SERVICES:
        return await cb.answer("Topilmadi", show_alert=True)
    title, price, need, desc = SERVICES[key]
    await state.update_data(service=key)
    if key == "style":
        await state.set_state(Order.style)
        await show(cb, f"<b>{title}</b>\n{desc}\n\nNarxi: {fmt(price)} so'm\n\nUslubni tanlang:",
                                   reply_markup=styles_menu())
    else:
        await state.set_state(Order.material)
        ask = "videoni yuboring" if need == "video" else "matn / tavsifni yozing"
        await show(cb, f"<b>{title}</b>\n{desc}\n\nNarxi: {fmt(price)} so'm\n\n👉 {ask}.",
                                   reply_markup=cancel_kb())
    await cb.answer()


@router.callback_query(Order.style, F.data.startswith("sty:"))
async def pick_style(cb: CallbackQuery, state: FSMContext):
    style = STYLES[int(cb.data.split(":")[1])]
    await state.update_data(style=style)
    await state.set_state(Order.material)
    await show(cb, f"Uslub: <b>{style}</b>\n\n👉 Endi videongizni yuboring (5–10 soniya, 50 MB gacha).",
                               reply_markup=cancel_kb())
    await cb.answer()


@router.message(Order.material)
async def get_material(msg: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    need = SERVICES[data["service"]][2]
    if need == "video":
        vid = msg.video or (msg.document if msg.document and (msg.document.mime_type or "").startswith("video") else None)
        if not vid:
            return await msg.answer("Iltimos, video fayl yuboring.", reply_markup=cancel_kb())
        await state.update_data(material_type="video", material=vid.file_id)
    else:
        if not msg.text:
            return await msg.answer("Iltimos, matn yozing.", reply_markup=cancel_kb())
        if data["service"] == "voice" and len(msg.text) > 1000:
            return await msg.answer("Matn 1000 belgidan oshmasin.", reply_markup=cancel_kb())
        await state.update_data(material_type="text", material=msg.text)
    price, disc = await final_price(msg.from_user.id, data["service"])
    await state.update_data(price=price, disc=disc)
    card = await db.get_setting("card_number", CARD_NUMBER)
    owner = await db.get_setting("card_owner", CARD_OWNER)
    if not card:
        # No card configured yet: register the order and let the admin send payment details.
        d = await state.get_data()
        oid = await db.create(msg.from_user.id, msg.from_user.username, d["service"], d.get("style"),
                              price, d["material_type"], d["material"], None)
        if disc:
            await db.use_coupon(msg.from_user.id)
        await state.clear()
        await msg.answer(f"✅ Buyurtma <b>#{oid}</b> qabul qilindi ({fmt(price)} so'm). "
                         "To'lov ma'lumotini admin tez orada shu yerga yuboradi.", reply_markup=main_menu())
        await notify_admins(bot, msg, oid, d, price, None)
        return
    await state.set_state(Order.receipt)
    await msg.answer(
        f"💳 <b>To'lov</b>: {fmt(price)} so'm" + (" (🎟 20% chegirma kuponi qo'llandi)" if disc else "") + f"\n\nKarta: <code>{card}</code>\nEgasi: {initials(owner)}\n\n"
        "To'lagach, <b>chek skrinshotini</b> shu yerga yuboring.", reply_markup=cancel_kb())


@router.message(Order.receipt, F.photo | F.document)
async def get_receipt(msg: Message, state: FSMContext, bot: Bot):
    receipt = msg.photo[-1].file_id if msg.photo else msg.document.file_id
    d = await state.get_data()
    price = d.get("price") or SERVICES[d["service"]][1]
    oid = await db.create(msg.from_user.id, msg.from_user.username, d["service"], d.get("style"),
                          price, d["material_type"], d["material"], receipt)
    if d.get("disc"):
        await db.use_coupon(msg.from_user.id)
    await state.clear()
    await msg.answer(f"✅ Buyurtma <b>#{oid}</b> qabul qilindi. To'lov tekshirilgach, ishni boshlaymiz.",
                     reply_markup=main_menu())
    await notify_admins(bot, msg, oid, d, price, receipt, bool(msg.photo))


async def notify_admins(bot, msg, oid, d, price, receipt, is_photo=True):
    caption = (f"🆕 Buyurtma #{oid}\n{SERVICES[d['service']][0]}\nUslub: {d.get('style') or '-'}\n"
               f"Narx: {fmt(price)} so'm\nMijoz: @{msg.from_user.username or '-'} (id {msg.from_user.id})")
    for admin in ADMIN_IDS:
        if receipt is None:
            await bot.send_message(admin, caption, reply_markup=admin_order_kb(oid))
        elif is_photo:
            await bot.send_photo(admin, receipt, caption=caption, reply_markup=admin_order_kb(oid))
        else:
            await bot.send_document(admin, receipt, caption=caption, reply_markup=admin_order_kb(oid))
        if d["material_type"] == "video":
            await bot.send_video(admin, d["material"], caption=f"#{oid} material")
        else:
            await bot.send_message(admin, f"#{oid} material:\n{d['material']}")


@router.message(Order.receipt)
async def receipt_wrong(msg: Message):
    await msg.answer("Chekni rasm yoki fayl ko'rinishida yuboring.", reply_markup=cancel_kb())
