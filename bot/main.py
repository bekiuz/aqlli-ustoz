"""
Aqlli Ustoz — O‘zbek tilida AI o‘qituvchi Telegram bot
"""

import asyncio
import logging
import os
from collections import OrderedDict

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command, CommandStart
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from dotenv import load_dotenv

from ai_client import AIClient

load_dotenv()

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Bot
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN topilmadi! .env faylini tekshiring.")

bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

# AI client
ai = AIClient()

# Har bir foydalanuvchi uchun suhbat tarixi (xotirada saqlanadi)
# Keyinchalik database ga o‘tkazish mumkin
user_histories: OrderedDict[int, list[dict]] = OrderedDict()
MAX_HISTORY = 10  # Oxirgi 10 ta xabar jufti
MAX_ACTIVE_USERS = 2000  # Xotirada saqlanadigan faol suhbatlar soni

def get_user_history(user_id: int) -> list[dict]:
    """Suhbatni LRU tartibida qaytaradi va xotira hajmini cheklaydi."""
    history = user_histories.pop(user_id, [])
    user_histories[user_id] = history
    while len(user_histories) > MAX_ACTIVE_USERS:
        user_histories.popitem(last=False)
    return history

def clear_user_history(user_id: int) -> None:
    user_histories.pop(user_id, None)


def split_telegram_text(text: str, limit: int = 3500):
    """Split text by Telegram's UTF-16 length budget without cutting characters."""
    chunk = []
    units = 0
    for char in text:
        char_units = 2 if ord(char) > 0xFFFF else 1
        if units + char_units > limit and chunk:
            yield "".join(chunk)
            chunk = []
            units = 0
        chunk.append(char)
        units += char_units
    if chunk:
        yield "".join(chunk)


# ========== Handlers ==========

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

    # Typing holati
    await bot.send_chat_action(message.chat.id, "typing")

    try:
        history = get_user_history(user_id)

        # AI dan javob olish
        reply = (await ai.chat(user_text, history) or "").strip()
        if not reply:
            await message.answer("Hozircha javob tayyor bo‘lmadi. Savolni boshqacha yozib qayta urinib ko‘ring.")
            return

        # Tarixga qo‘shish
        history.append({"role": "user", "content": user_text})
        history.append({"role": "assistant", "content": reply})

        # Tarixni cheklash
        if len(history) > MAX_HISTORY * 2:
            history[:] = history[-(MAX_HISTORY * 2):]

        # Telegram xabar limiti va AI matnidagi HTML belgilaridan himoya.
        for chunk in split_telegram_text(reply):
            await message.answer(chunk, parse_mode=None)

    except Exception as e:
        logger.error(f"Xatolik: {e}", exc_info=True)
        await message.answer(
            "Kechirasiz, hozir javob bera olmadim. 😔\n"
            "Birozdan keyin qayta urinib ko‘ring yoki /clear buyrug‘ini bosing."
        )


# ========== Main ==========

async def main():
    logger.info(f"Aqlli Ustoz ishga tushmoqda... Provider: {ai.provider}")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
