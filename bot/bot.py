import asyncio
import logging
import os

from database import init_db, save_kino, get_kino, delete_kino, count_kino
from keep_alive import keep_alive

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.enums import ChatMemberStatus
from aiogram.exceptions import TelegramConflictError, TelegramNetworkError
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardRemove,
)

logging.basicConfig(level=logging.INFO)

API_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
if not API_TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN muhit o'zgaruvchisi o'rnatilmagan")

ADMIN_ID = 8666529895
CHANNEL_ID = -1003670785645

bot = Bot(token=API_TOKEN)
dp = Dispatcher()


async def is_subscribed(user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(chat_id="@x1hkmvv", user_id=user_id)
        return member.status in (
            ChatMemberStatus.CREATOR,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.MEMBER,
        )
    except Exception:
        return False


def get_subscribe_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📢 Kanalga a'zo bo'lish", url="https://t.me/x1hkmvv")],
        [InlineKeyboardButton(text="✅ Tekshirish", callback_data="check_subscription")],
    ])


async def send_subscribe_prompt(message: Message) -> None:
    keyboard = get_subscribe_keyboard()
    await message.answer(
        "🔒 <b>Botdan foydalanish uchun</b>\n\n"
        "Quyidagi kanalga obuna bo'ling va <b>Tekshirish</b> tugmasini bosing.",
        reply_markup=keyboard,
        parse_mode="HTML",
    )


@dp.message(Command("start"))
async def start_cmd(message: Message):
    if not await is_subscribed(message.from_user.id):
        await send_subscribe_prompt(message)
        return
    await message.answer(
        "🎬 <b>Kino Botga xush kelibsiz!</b>\n\nKino ko'rish uchun uning kodini yozib yuboring.",
        reply_markup=ReplyKeyboardRemove(),
        parse_mode="HTML",
    )


@dp.message(Command("stats"))
async def stats_cmd(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    total = count_kino()
    await message.answer(
        f"📊 <b>Statistika</b>\n\nJami kinolar soni: <b>{total}</b>",
        parse_mode="HTML",
    )


@dp.message(Command("delete"))
async def delete_cmd(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("Foydalanish: /delete &lt;kod&gt;", parse_mode="HTML")
        return
    code = args[1].strip()
    if delete_kino(code):
        await message.answer(
            f"🗑 <b>O'chirildi:</b> <code>{code}</code>",
            parse_mode="HTML",
        )
    else:
        await message.answer(
            f"❌ <code>{code}</code> kodi topilmadi.",
            parse_mode="HTML",
        )


@dp.message(F.video)
async def save_video(message: Message):
    if message.from_user.id == ADMIN_ID:
        if message.caption:
            kino_code = message.caption.strip()
            file_id = message.video.file_id
            save_kino(kino_code, file_id)
            total = count_kino()
            await message.answer(
                f"✅ <b>Kino saqlandi!</b>\nKod: <code>{kino_code}</code>\n"
                f"📦 Jami kinolar: <b>{total}</b>",
                reply_markup=ReplyKeyboardRemove(),
                parse_mode="HTML",
            )
        else:
            await message.answer(
                "⚠️ <b>Xato!</b> Videoni yuborayotganingizda izohiga (caption) kino kodini yozing.",
                reply_markup=ReplyKeyboardRemove(),
                parse_mode="HTML",
            )
    else:
        await message.answer(
            "❌ Siz admin emassiz, video yuklay olmaysiz!",
            reply_markup=ReplyKeyboardRemove(),
        )


@dp.message(F.text)
async def get_video(message: Message):
    if message.from_user.id != ADMIN_ID:
        if not await is_subscribed(message.from_user.id):
            await send_subscribe_prompt(message)
            return

    code = message.text.strip()
    file_id = get_kino(code)
    if file_id:
        await bot.send_video(
            message.chat.id,
            file_id,
            caption=f"🎬 Kino kodi: {code}\n\nDo'stlaringizga ham ulashing!",
        )
    else:
        if message.from_user.id != ADMIN_ID:
            await message.answer(
                "❌ Afsuski, bunday kodli kino topilmadi.",
                reply_markup=ReplyKeyboardRemove(),
            )


@dp.callback_query(F.data == "check_subscription")
async def check_subscription_callback(callback: CallbackQuery):
    if await is_subscribed(callback.from_user.id):
        await callback.message.edit_text(
            "✅ <b>Obuna tasdiqlandi!</b>\n\n"
            "🎬 Kino ko'rish uchun uning kodini yozib yuboring.",
            parse_mode="HTML",
        )
    else:
        await callback.answer(
            "❌ Siz hali kanalga obuna bo'lmagansiz! Avval obuna bo'ling.",
            show_alert=True,
        )


async def run_polling():
    retry_delay = 2
    while True:
        try:
            logging.info("Bot starting polling...")
            await bot.delete_webhook(drop_pending_updates=True)
            await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
        except TelegramConflictError:
            logging.warning(f"409 Conflict: another instance running. Retrying in {retry_delay}s...")
            await asyncio.sleep(retry_delay)
            retry_delay = min(retry_delay * 2, 30)
        except TelegramNetworkError as e:
            logging.error(f"Network error: {e}. Retrying in {retry_delay}s...")
            await asyncio.sleep(retry_delay)
        except Exception as e:
            logging.error(f"Unexpected crash: {e}. Restarting in {retry_delay}s...")
            await asyncio.sleep(retry_delay)
        else:
            retry_delay = 2


async def main():
    init_db()
    keep_alive()
    await run_polling()


if __name__ == "__main__":
    asyncio.run(main())
