import asyncio
import hmac
import json
import os

from pathlib import Path
from dotenv import load_dotenv

from flask import Flask, abort, request
from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.types import Update

# Находит .env в той же папке, где лежит этот скрипт
# env_path = Path(__file__).resolve().parent / '.env'
load_dotenv(Path(__file__).resolve().parent / ".env", override=True)

TOKEN = os.getenv("TOKEN")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
WEBHOOK_PATH = os.getenv("WEBHOOK_PATH")
PROXY_URL = os.getenv("PROXY_URL")

if not TOKEN:
    raise RuntimeError("Не задан TOKEN")

if not WEBHOOK_SECRET:
    raise RuntimeError("Не задан WEBHOOK_SECRET")

if not WEBHOOK_PATH:
    raise RuntimeError("Не задан WEBHOOK_PATH")

app = Flask(__name__)
dp = Dispatcher()

@dp.message()
async def echo_message(message):
    await message.answer(f"Вы написали: {message.text}")

async def process_update(data: dict):
    session = AiohttpSession(proxy=PROXY_URL) if PROXY_URL else AiohttpSession()
    bot = Bot(token=TOKEN, session=session)

    try:
        update = Update.model_validate(data, context={"bot": bot})
        await dp.feed_update(bot, update)
    finally:
        await bot.session.close()

@app.get("/")
@app.get("/health")
def health():
    return "OK", 200

@app.post(f"/telegram/{WEBHOOK_PATH}")
def telegram_webhook():
    # Проверяем секретный заголовок, который присылает Telegram.
    received_secret = request.headers.get(
        "X-Telegram-Bot-Api-Secret-Token", ""
    )

    if not hmac.compare_digest(received_secret, WEBHOOK_SECRET):
        abort(403)

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        abort(400)

    asyncio.run(process_update(data))
    return "OK", 200