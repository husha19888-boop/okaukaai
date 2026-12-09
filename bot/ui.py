from aiogram.types import CallbackQuery


async def show(cb: CallbackQuery, text: str, **kw):
    """Edit the message when it is text; otherwise (audio/photo) send a new one."""
    if cb.message.text is not None:
        try:
            return await cb.message.edit_text(text, **kw)
        except Exception:
            pass
    return await cb.message.answer(text, **kw)
