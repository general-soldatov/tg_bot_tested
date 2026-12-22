import asyncio
import os

from dotenv import load_dotenv
from aiogram import Bot
from aiogram.client.session.aiohttp import AiohttpSession

load_dotenv()

TOKEN = os.getenv("TOKEN")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
WEBHOOK_PATH = os.getenv("WEBHOOK_PATH")
PA_DOMAIN = os.getenv("PA_DOMAIN")
PROXY_URL = os.getenv("PROXY_URL")


async def main():
    if not all([TOKEN, WEBHOOK_SECRET, WEBHOOK_PATH, PA_DOMAIN]):
        raise RuntimeError("Проверьте переменные окружения")

    session = AiohttpSession(proxy=PROXY_URL) if PROXY_URL else AiohttpSession()
    bot = Bot(token=TOKEN, session=session)

    webhook_url = (
        f"https://{PA_DOMAIN}/telegram/{WEBHOOK_PATH}"
    )

    try:
        await bot.set_webhook(
            url=webhook_url,
            secret_token=WEBHOOK_SECRET,
        )

        info = await bot.get_webhook_info()
        print("Webhook URL:", info.url)
        print("Pending updates:", info.pending_update_count)
        print("Last error:", info.last_error_message)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())