"""Professional robustness middlewares for the bot."""
import time
from collections import defaultdict

from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery

from config import ADMIN_IDS


class ThrottleMiddleware(BaseMiddleware):
    """Per-user flood control.

    Allows up to `rate` events per `per` seconds per user; extra events in that
    window are dropped. The user is told once per `notify_cooldown` seconds so a
    flood does not produce a flood of warnings. Admins are never throttled.
    """

    def __init__(self, rate: int = 6, per: float = 3.0, notify_cooldown: float = 8.0):
        self.rate = rate
        self.per = per
        self.notify_cooldown = notify_cooldown
        self._hits: dict[int, list[float]] = defaultdict(list)
        self._notified: dict[int, float] = {}

    async def __call__(self, handler, event, data):
        user = data.get("event_from_user")
        if user is None or user.id in ADMIN_IDS:
            return await handler(event, data)
        uid = user.id
        now = time.monotonic()
        hits = self._hits[uid]
        cutoff = now - self.per
        hits[:] = [t for t in hits if t > cutoff]
        if len(hits) >= self.rate:
            last = self._notified.get(uid, 0.0)
            if now - last > self.notify_cooldown:
                self._notified[uid] = now
                try:
                    if isinstance(event, CallbackQuery):
                        await event.answer("⏳ Birozdan so'ng urinib ko'ring", show_alert=False)
                    elif isinstance(event, Message):
                        await event.answer("⏳ Juda tez yuboryapsiz — biroz kuting.")
                except Exception:
                    pass
            return None  # drop the flooded event
        hits.append(now)
        return await handler(event, data)
