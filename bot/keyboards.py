from aiogram.utils.keyboard import InlineKeyboardBuilder
from catalog import SERVICES, STYLES, PARTNERS


def main_menu():
    b = InlineKeyboardBuilder()
    b.button(text="🕌 YANGI: Namoz Vaqtlari ilovasi (bepul)", callback_data="namoz")
    b.button(text="🎙 YANGI: Ovoz ilovasi — ro'yxatga yoziling", callback_data="voiceapp")
    b.button(text="💎 Ilovani sotib olish (50 000 so'm / oy)", callback_data="obuna_buy")
    b.button(text="📱 Qurilma ulash (telefon + kompyuter)", callback_data="pair_device")
    b.button(text="🎁 Bepul ovoz sinovi", callback_data="trial")
    b.button(text="✨ Rasm sifatini yaxshilash (bepul)", callback_data="enh")
    b.button(text="🛒 Xizmatlar", callback_data="services")
    b.button(text="👥 Do'stni taklif qilish (20% chegirma)", callback_data="ref")
    b.button(text="🔗 AI dasturlar (hamkor)", callback_data="partners")
    b.button(text="📦 Buyurtmalarim", callback_data="my")
    b.button(text="ℹ️ Biz haqimizda", callback_data="about")
    b.adjust(1)
    return b.as_markup()


def services_menu():
    b = InlineKeyboardBuilder()
    for key, (title, price, *_rest) in SERVICES.items():
        b.button(text=f"{title} — {price:,} so'm".replace(",", " "), callback_data=f"svc:{key}")
    b.button(text="⬅️ Orqaga", callback_data="home")
    b.adjust(1)
    return b.as_markup()


def styles_menu():
    b = InlineKeyboardBuilder()
    for i, s in enumerate(STYLES):
        b.button(text=s, callback_data=f"sty:{i}")
    b.button(text="❌ Bekor qilish", callback_data="cancel")
    b.adjust(2)
    return b.as_markup()


def partners_menu():
    b = InlineKeyboardBuilder()
    for title, url in PARTNERS:
        b.button(text=title, url=url)
    b.button(text="⬅️ Orqaga", callback_data="home")
    b.adjust(1)
    return b.as_markup()


def cancel_kb():
    b = InlineKeyboardBuilder()
    b.button(text="❌ Bekor qilish", callback_data="cancel")
    return b.as_markup()


def admin_order_kb(order_id: int):
    b = InlineKeyboardBuilder()
    b.button(text="✅ To'lov tasdiqlandi", callback_data=f"adm:ok:{order_id}")
    b.button(text="❌ Rad etish", callback_data=f"adm:no:{order_id}")
    b.button(text="📤 Natijani yuborish", callback_data=f"adm:dl:{order_id}")
    b.adjust(2, 1)
    return b.as_markup()


def enhance_kb():
    b = InlineKeyboardBuilder()
    b.button(text="⬅️ Menyuga qaytish", callback_data="home")
    return b.as_markup()


def admin_enh_kb(user_id: int):
    b = InlineKeyboardBuilder()
    b.button(text="🚫 Bu foydalanuvchini bloklash", callback_data=f"enhblock:{user_id}")
    b.button(text="✅ Blokni yechish", callback_data=f"enhunblock:{user_id}")
    b.adjust(1)
    return b.as_markup()


def enhance_filters_kb():
    from enhance_img import FILTERS
    b = InlineKeyboardBuilder()
    for key, label in FILTERS.items():
        b.button(text=label, callback_data=f"enhf:{key}")
    b.button(text="⬅️ Menyuga qaytish", callback_data="home")
    b.adjust(2)
    return b.as_markup()
