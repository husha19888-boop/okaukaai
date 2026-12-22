import asyncio
import glob
import logging
import os
import ssl
import time

import aiohttp

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.types import ErrorEvent

import db
from config import BOT_TOKEN, ADMIN_IDS, DB_PATH
from middlewares import ThrottleMiddleware
from handlers import admin, channel, namoz, growth, order, start, enhance, waitlist, pairing, obuna, tasks as task_handlers


def make_session():
    """Use HTTPS_PROXY / custom CA bundle when the host requires it (e.g. sandboxed cloud)."""
    session = AiohttpSession()
    ca = os.getenv("SSL_CERT_FILE") or (os.path.exists("/root/.ccr/ca-bundle.crt") and "/root/.ccr/ca-bundle.crt")
    if ca:
        session._connector_init["ssl"] = ssl.create_default_context(cafile=ca)
    if os.getenv("HTTPS_PROXY") or os.getenv("https_proxy"):
        orig = session.create_session

        async def create_session():
            if session._should_reset_connector:
                await session.close()
            if session._session is None or session._session.closed:
                session._session = aiohttp.ClientSession(
                    connector=session._connector_type(**session._connector_init),
                    headers={"User-Agent": "aiogram"}, trust_env=True)
                session._should_reset_connector = False
            return session._session

        session.create_session = create_session
    return session


async def backup_loop():
    """Periodic SQLite-safe backup of the orders DB; keeps the last 12 copies."""
    bdir = os.path.join(os.path.dirname(os.path.abspath(DB_PATH)), "backups")
    os.makedirs(bdir, exist_ok=True)
    while True:
        try:
            if os.path.exists(DB_PATH):
                dst = os.path.join(bdir, f"orders-{time.strftime('%Y%m%d-%H%M%S')}.db")
                await db.backup_db(dst)
                old = sorted(glob.glob(os.path.join(bdir, "orders-*.db")))[:-12]
                for f in old:
                    try:
                        os.remove(f)
                    except OSError:
                        pass
                logging.info("DB backup saved: %s", os.path.basename(dst))
        except Exception as e:
            logging.warning("DB backup failed: %s", e)
        await asyncio.sleep(6 * 3600)  # har 6 soatda


async def main():
    logging.basicConfig(level=logging.INFO)
    if not BOT_TOKEN:
        raise SystemExit("BOT_TOKEN .env faylida yo'q")
    await db.init()
    await db.init_growth()
    await db.init_enhance()
    await db.set_setting("started_at", str(int(time.time())))
    bot = Bot(BOT_TOKEN, session=make_session(), default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()

    # Flood himoyasi — bir odam botni bosib tashlay olmaydi (admin chetlab o'tadi)
    dp.message.middleware(ThrottleMiddleware())
    dp.callback_query.middleware(ThrottleMiddleware())

    @dp.update.outer_middleware()
    async def log_updates(handler, event, data):
        ev = event.event
        chat = getattr(ev, "chat", None)
        logging.info("UPD type=%s chat=%s %s %s", event.event_type, getattr(chat, "id", None),
                     getattr(chat, "type", None), getattr(chat, "title", None))
        return await handler(event, data)

    # Global xato ushlagich — bitta handlerdagi xato butun botni yiqitmaydi
    @dp.errors()
    async def on_error(event: ErrorEvent):
        logging.exception("Handler xatosi: %s", event.exception)
        try:
            upd = event.update
            if upd.message:
                await upd.message.answer("⚠️ Kichik xatolik yuz berdi. Birozdan so'ng qayta urinib ko'ring.")
            elif upd.callback_query:
                await upd.callback_query.answer("Xatolik. Qayta urinib ko'ring.", show_alert=False)
        except Exception:
            pass
        return True  # xato hal qilindi deb belgilaymiz — polling davom etadi

    dp.include_router(channel.router)
    dp.include_router(namoz.router)   # Namoz Vaqtlari ilovasi (APK tarqatish)
    dp.include_router(admin.router)   # admin first so its filters win
    dp.include_router(growth.router)
    dp.include_router(order.router)
    dp.include_router(enhance.router)
    dp.include_router(waitlist.router)
    dp.include_router(pairing.router)
    dp.include_router(obuna.router)
    dp.include_router(start.router)
    dp.include_router(task_handlers.router)   # oxirida: boshqa hech narsa ushlamagan admin xabarlari = vazifa

    asyncio.create_task(backup_loop())

    # Polling'ni qayta-ulanish bilan o'raymiz: vaqtincha tarmoq uzilishi botni o'ldirmasin
    try:
        while True:
            try:
                await bot.delete_webhook(drop_pending_updates=False)
                await dp.start_polling(bot, handle_signals=True)
                break  # toza to'xtash (signal) — chiqamiz
            except asyncio.CancelledError:
                raise
            except Exception as e:
                logging.exception("Polling uzildi, 5s dan keyin qayta ulanamiz: %s", e)
                await asyncio.sleep(5)
    finally:
        await bot.session.close()  # toza yopilish — keyingi nusxa 409 Conflict ko'rmaydi


if __name__ == "__main__":
    asyncio.run(main())
