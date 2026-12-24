"""
Aqlli Ustoz — O‘zbek tilida AI o‘qituvchi Telegram bot
"""

import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command, CommandStart
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from dotenv import load_dotenv

from ai_client import AIClient
from history_store import (
    MAX_HISTORY,
    clear_user_history,
    get_user_history,
    trim_user_history,
    user_histories,
)

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN topilmadi! .env faylini tekshiring.")

bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
ai = AIClient()


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    clear_user_history(message.from_user.id)
    text = (
        "Assalomu alaykum! 👋\n\n"
        "Men <b>Aqlli Ustoz</b>man — o‘zbek tilida gaplashadigan AI o‘qituvchi.\n\n"
        "📚 Men yordam bera olaman:\n"
        "• Matematika\n"
        "• Ingliz tili\n"
        "• Fizika, Kimyo, Biologiya\n"
        "• Dasturlash asoslari\n"
        "• DTS va IELTS ga tayyorlov\n\n"
        "Shunchaki savolingizni yozing yoki misol yuboring!\n\n"
        "Buyruqlar:\n"
        "/start — Qayta boshlash\n"
        "/clear — Suhbat tarixini tozalash\n"
        "/help — Yordam"
    )
    await message.answer(text)


@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    text = (
        "<b>Aqlli Ustoz — Yordam</b>\n\n"
        "Men sizga maktab fanlari bo‘yicha tushuntirish beraman.\n\n"
        "<b>Qanday ishlatish:</b>\n"
        "1. Oddiy savol yozing (masalan: “Kvadrat tenglama nima?”)\n"
        "2. Misollarni yuboring (masalan: “2x + 5 = 15 ni yech”)\n"
        "3. Ingliz tili qoidalarini so‘rang\n\n"
        "<b>Buyruqlar:</b>\n"
        "/start — Botni qayta ishga tushirish\n"
        "/clear — Suhbat xotirasini tozalash\n"
        "/help — Ushbu yordam\n\n"
        "Savolingizni yozing, men yordam beraman! 🚀"
    )
    await message.answer(text)


@dp.message(Command("clear"))
async def cmd_clear(message: types.Message):
    clear_user_history(message.from_user.id)
    await message.answer("✅ Suhbat tarixi tozalandi. Yangi savol berishingiz mumkin!")


@dp.message(F.text)
async def handle_message(message: types.Message):
    user_id = message.from_user.id
    user_text = message.text.strip()
    if not user_text:
        return

    await bot.send_chat_action(message.chat.id, "typing")

    try:
        history = get_user_history(user_id)
        reply = await ai.chat(user_text, history)
        history.append({"role": "user", "content": user_text})
        history.append({"role": "assistant", "content": reply})
        trim_user_history(user_id)
        await message.answer(reply)
    except Exception as e:
        logger.error("Xatolik: %s", e, exc_info=True)
        await message.answer(
            "Kechirasiz, hozir javob bera olmadim. 😔\n"
            "Birozdan keyin qayta urinib ko‘ring yoki /clear buyrug‘ini bosing."
        )


async def main():
    logger.info("Aqlli Ustoz ishga tushmoqda... Provider: %s", ai.provider)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
