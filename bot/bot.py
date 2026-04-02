import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message

logging.basicConfig(level=logging.INFO)

API_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
if not API_TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN muhit o'zgaruvchisi o'rnatilmagan")

ADMIN_ID = 8666529895

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

kino_db = {}


@dp.message(Command("start"))
async def start_cmd(message: Message):
    await message.answer("🎬 **Kino Botga xush kelibsiz!**\n\nKino ko'rish uchun uning kodini yozib yuboring.")


@dp.message(F.video)
async def save_video(message: Message):
    if message.from_user.id == ADMIN_ID:
        if message.caption:
            kino_code = message.caption
            file_id = message.video.file_id
            kino_db[kino_code] = file_id
            await message.answer(f"✅ **Kino saqlandi!**\nKod: `{kino_code}`")
        else:
            await message.answer("⚠️ **Xato!** Videoni yuborayotganingizda izohiga (caption) kino kodini yozing.")
    else:
        await message.answer("Siz admin emassiz, video yuklay olmaysiz! ❌")


@dp.message(F.text)
async def get_video(message: Message):
    code = message.text
    if code in kino_db:
        await bot.send_video(
            message.chat.id,
            kino_db[code],
            caption=f"🎬 Kino kodi: {code}\n\nDo'stlaringizga ham ulashing!"
        )
    else:
        if message.from_user.id != ADMIN_ID:
            await message.answer("❌ Afsuski, bunday kodli kino topilmadi.")


async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
