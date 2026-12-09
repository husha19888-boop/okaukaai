import asyncio
import logging
import os
import ssl

import aiohttp

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.client.session.aiohttp import AiohttpSession

import db
from config import BOT_TOKEN
from handlers import admin, channel, growth, order, start, enhance, tasks as task_handlers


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


async def main():
    logging.basicConfig(level=logging.INFO)
    if not BOT_TOKEN:
        raise SystemExit("BOT_TOKEN .env faylida yo'q")
    await db.init()
    await db.init_growth()
    await db.init_enhance()
    bot = Bot(BOT_TOKEN, session=make_session(), default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()

    @dp.update.outer_middleware()
    async def log_updates(handler, event, data):
        ev = event.event
        chat = getattr(ev, "chat", None)
        logging.info("UPD type=%s chat=%s %s %s", event.event_type, getattr(chat, "id", None),
                     getattr(chat, "type", None), getattr(chat, "title", None))
        return await handler(event, data)
    dp.include_router(channel.router)
    dp.include_router(admin.router)   # admin first so its filters win
    dp.include_router(growth.router)
    dp.include_router(order.router)
    dp.include_router(enhance.router)
    dp.include_router(start.router)
    dp.include_router(task_handlers.router)   # oxirida: boshqa hech narsa ushlamagan admin xabarlari = vazifa
    await bot.delete_webhook(drop_pending_updates=False)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
