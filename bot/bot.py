import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    BotCommand,
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN environment variable is not set")

bot = Bot(token=TOKEN)
dp = Dispatcher()


def main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Help"), KeyboardButton(text="About")],
            [KeyboardButton(text="Echo mode")],
        ],
        resize_keyboard=True,
    )


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    name = message.from_user.first_name if message.from_user else "there"
    await message.answer(
        f"Hello, {name}! I'm your Telegram bot powered by aiogram.\n\n"
        "Use the menu below or type /help to see available commands.",
        reply_markup=main_keyboard(),
    )


@dp.message(Command("help"))
@dp.message(F.text == "Help")
async def cmd_help(message: Message) -> None:
    await message.answer(
        "<b>Available commands:</b>\n\n"
        "/start — Welcome message\n"
        "/help — Show this help\n"
        "/about — About this bot\n"
        "/echo &lt;text&gt; — Bot echoes your text\n"
        "/dismiss — Remove the keyboard\n\n"
        "You can also tap the buttons in the menu below.",
        parse_mode="HTML",
        reply_markup=main_keyboard(),
    )


@dp.message(Command("about"))
@dp.message(F.text == "About")
async def cmd_about(message: Message) -> None:
    await message.answer(
        "<b>About this bot</b>\n\n"
        "Built with <a href='https://docs.aiogram.dev/'>aiogram 3</a> — "
        "an async Python framework for the Telegram Bot API.\n\n"
        "Ready to be extended with your own logic!",
        parse_mode="HTML",
        reply_markup=main_keyboard(),
    )


@dp.message(Command("echo"))
async def cmd_echo(message: Message) -> None:
    args = message.text.split(maxsplit=1)
    if len(args) < 2 or not args[1].strip():
        await message.answer("Usage: /echo <your text>")
        return
    await message.answer(args[1])


@dp.message(F.text == "Echo mode")
async def echo_mode_prompt(message: Message) -> None:
    await message.answer(
        "Echo mode: send me any message and I'll repeat it back.\n"
        "Use /start to go back to the main menu.",
        reply_markup=ReplyKeyboardRemove(),
    )


@dp.message(Command("dismiss"))
async def cmd_dismiss(message: Message) -> None:
    await message.answer("Keyboard dismissed.", reply_markup=ReplyKeyboardRemove())


@dp.message(F.text)
async def echo_handler(message: Message) -> None:
    await message.answer(f"You said: {message.text}")


@dp.message(F.photo)
async def photo_handler(message: Message) -> None:
    await message.answer("Nice photo! I received it but I can't display images here.")


@dp.message(F.sticker)
async def sticker_handler(message: Message) -> None:
    await message.answer(f"Cool sticker! Its emoji is: {message.sticker.emoji}")


async def set_commands() -> None:
    commands = [
        BotCommand(command="start", description="Start the bot"),
        BotCommand(command="help", description="Show help"),
        BotCommand(command="about", description="About this bot"),
        BotCommand(command="echo", description="Echo a message"),
        BotCommand(command="dismiss", description="Remove keyboard"),
    ]
    await bot.set_my_commands(commands)


async def main() -> None:
    logger.info("Starting bot...")
    await bot.delete_webhook(drop_pending_updates=True)
    await set_commands()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
