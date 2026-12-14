import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.filters import Command, CommandStart
from aiogram.filters.callback_data import CallbackData
from aiogram.types import (
    CallbackQuery,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv

load_dotenv()

PROXY_URL = os.getenv("PROXY_URL")

import os
import aiohttp
from aiogram import Bot
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.exceptions import TelegramNetworkError

# Убедитесь, что переменная окружения прокси задана
os.environ["HTTPS_PROXY"] = "http://proxy.server:3128"
os.environ["HTTP_PROXY"] = "http://proxy.server:3128"

class PythonAnywhereSession(AiohttpSession):
    async def create_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            connector = aiohttp.TCPConnector(force_close=True)
            self._session = aiohttp.ClientSession(
                connector=connector,
                trust_env=True,
            )
        return self._session

    async def make_request(self, bot, method, timeout=None):
        max_retries = 5
        for attempt in range(max_retries):
            try:
                return await super().make_request(bot, method, timeout=timeout)
            except TelegramNetworkError as e:
                if "503" in str(e) and attempt < max_retries - 1:
                    # Ждем от 1 до 5 секунд перед повторной попыткой
                    await asyncio.sleep(1.5 * (attempt + 1))
                    continue
                raise

session = PythonAnywhereSession()

bot = Bot(token=os.getenv("TOKEN"), session=session)
dp = Dispatcher()

BTN_SCHEDULE = "📅 Расписание"
BTN_SIGNUP = "✍️ Записаться"

main_menu = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text=BTN_SCHEDULE), KeyboardButton(text=BTN_SIGNUP)]],
    resize_keyboard=True,
    input_field_placeholder="Выберите пункт меню",
)


class CourseCallback(CallbackData, prefix="course"):
    name: str


def courses_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="🐍 Python", callback_data=CourseCallback(name="python"))
    builder.button(text="🤖 Arduino", callback_data=CourseCallback(name="arduino"))
    builder.adjust(1)
    return builder.as_markup()


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer("Привет! Что тебя интересует?", reply_markup=main_menu)


@dp.message(F.text == BTN_SCHEDULE)
async def schedule(message: Message):
    await message.answer("Занятия проходят по вторникам и четвергам в 17:00")


@dp.message(F.text == BTN_SIGNUP)
async def signup(message: Message):
    await message.answer("На какой кружок записываемся?", reply_markup=courses_kb())


@dp.callback_query(CourseCallback.filter())
async def sign_course(callback: CallbackQuery, callback_data: CourseCallback):
    await callback.answer()
    await callback.message.edit_text(f"Ты записан на кружок: {callback_data.name}")


if __name__ == "__main__":
    asyncio.run(dp.start_polling(bot))