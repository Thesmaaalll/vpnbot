import asyncio
import sqlite3
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

TOKEN = "9201839440:AAH9VHJGgQn16XhX13pdjjxMJ6vyRfwW6_g"
DB_PATH = "bot.db"


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                accepted INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        conn.commit()


def is_accepted(user_id: int) -> bool:
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT accepted FROM users WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        return bool(row and row[0] == 1)


def set_accepted(user_id: int) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO users (user_id, accepted)
            VALUES (?, 1)
            ON CONFLICT(user_id) DO UPDATE SET accepted = 1
            """,
            (user_id,),
        )
        conn.commit()


def tos_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Принимаю соглашение",
                    callback_data="accept_tos",
                )
            ]
        ]
    )


def vpn_menu_text() -> str:
    return (
        "Главное меню VPN\n\n"
        "• Статус: активно\n"
        "• Выберите действие в следующих шагах"
    )


dp = Dispatcher()


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    if not message.from_user:
        return
    if is_accepted(message.from_user.id):
        await message.answer(vpn_menu_text())
    else:
        await message.answer(
            "Перед началом работы примите пользовательское соглашение:",
            reply_markup=tos_keyboard(),
        )


@dp.callback_query(F.data == "accept_tos")
async def on_accept_tos(callback: CallbackQuery) -> None:
    if not callback.from_user:
        return
    set_accepted(callback.from_user.id)
    await callback.answer("Соглашение принято")
    if callback.message:
        await callback.message.answer(vpn_menu_text())


@dp.message()
async def any_message(message: Message) -> None:
    if not message.from_user:
        return
    if is_accepted(message.from_user.id):
        await message.answer(vpn_menu_text())
    else:
        await message.answer(
            "Сначала примите соглашение, чтобы открыть меню:",
            reply_markup=tos_keyboard(),
        )


async def main() -> None:
    init_db()
    bot = Bot(token=TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())