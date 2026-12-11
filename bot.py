import asyncio
import os
import sqlite3
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

TOKEN = os.getenv("BOT_TOKEN", "9201839440:AAH9VHJgGqN16XhX13pdjjxMj6vyRfwW6_g")
DB_PATH = os.getenv("DB_PATH", "/opt/vpnbot/bot.db")

TOS_URL = "https://telegra.ph/Polzovatelskoe-soglashenie-12-07-64"
PRIVACY_URL = "https://telegra.ph/Politika-konfidencialnosti-12-07-89"

TARIFFS = {
    "1m": ("1 месяц", 80),
    "3m": ("3 месяца", 230),
    "6m": ("6 месяцев", 420),
    "12m": ("12 месяцев", 800),
}

bot = Bot(token=TOKEN)
dp = Dispatcher()


def init_db() -> None:
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                accepted_tos INTEGER DEFAULT 0
            )
            """
        )
        conn.commit()


def has_accepted_tos(user_id: int) -> bool:
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT accepted_tos FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()
    return bool(row and row[0] == 1)


def set_accepted_tos(user_id: int) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO users (user_id, accepted_tos) VALUES (?, 1)
            ON CONFLICT(user_id) DO UPDATE SET accepted_tos = 1
            """,
            (user_id,),
        )
        conn.commit()


def tos_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📄 Пользовательское соглашение", url=TOS_URL)],
            [InlineKeyboardButton(text="🔒 Политика конфиденциальности", url=PRIVACY_URL)],
            [InlineKeyboardButton(text="✅ Принять и продолжить", callback_data="accept_tos")],
        ]
    )


def main_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🛒 Купить VPN", callback_data="menu_buy"),
                InlineKeyboardButton(text="ℹ️ Информация", callback_data="menu_info"),
            ],
            [
                InlineKeyboardButton(text="📱 Мой VPN", callback_data="menu_my"),
                InlineKeyboardButton(text="🎁 Попробовать бесплатно", callback_data="menu_trial"),
            ],
            [
                InlineKeyboardButton(text="💳 Пополнить", callback_data="menu_topup"),
                InlineKeyboardButton(text="🎟 Промокод", callback_data="menu_promo"),
            ],
            [
                InlineKeyboardButton(text="🤝 Партнёрка", callback_data="menu_ref"),
                InlineKeyboardButton(text="🛠 Помощь", callback_data="menu_help"),
            ],
        ]
    )


def buy_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="⚡ 1 месяц — 80 ₽", callback_data="buy_1m"),
                InlineKeyboardButton(text="🔥 3 месяца — 230 ₽", callback_data="buy_3m"),
            ],
            [
                InlineKeyboardButton(text="💎 6 месяцев — 420 ₽", callback_data="buy_6m"),
                InlineKeyboardButton(text="👑 12 месяцев — 800 ₽", callback_data="buy_12m"),
            ],
            [InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="back_main")],
        ]
    )


def info_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📄 Пользовательское соглашение", url=TOS_URL)],
            [InlineKeyboardButton(text="🔒 Политика конфиденциальности", url=PRIVACY_URL)],
            [InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="back_main")],
        ]
    )


async def send_main_menu(message: Message, edit: bool = False) -> None:
    text = (
        "🌐 <b>Главное меню VPN</b>\n\n"
        "🟢 <b>Статус:</b> активно\n"
        "👇 <b>Выберите нужный раздел:</b>"
    )
    if edit:
        await message.edit_text(text, reply_markup=main_menu_keyboard(), parse_mode="HTML")
    else:
        await message.answer(text, reply_markup=main_menu_keyboard(), parse_mode="HTML")


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    if not has_accepted_tos(message.from_user.id):
        await message.answer(
            "📜 <b>Перед началом работы</b>\n\n"
            "Ознакомьтесь с документами и нажмите <b>«Принять и продолжить»</b>:",
            reply_markup=tos_keyboard(),
            parse_mode="HTML",
        )
        return
    await send_main_menu(message, edit=False)


@dp.callback_query(F.data == "accept_tos")
async def on_accept_tos(callback: CallbackQuery) -> None:
    set_accepted_tos(callback.from_user.id)
    await callback.answer("Соглашение принято ✅")
    await send_main_menu(callback.message, edit=True)


@dp.callback_query(F.data == "back_main")
async def on_back_main(callback: CallbackQuery) -> None:
    await callback.answer()
    await send_main_menu(callback.message, edit=True)


@dp.callback_query(F.data == "menu_buy")
async def on_menu_buy(callback: CallbackQuery) -> None:
    await callback.answer()
    text = (
        "🛒 <b>Выбор тарифа VPN</b>\n\n"
        "⚡ <b>1 месяц</b> — 80 ₽\n"
        "🔥 <b>3 месяца</b> — 230 ₽\n"
        "💎 <b>6 месяцев</b> — 420 ₽\n"
        "👑 <b>12 месяцев</b> — 800 ₽\n\n"
        "Выберите срок подписки ниже:"
    )
    await callback.message.edit_text(text, reply_markup=buy_menu_keyboard(), parse_mode="HTML")


@dp.callback_query(F.data.startswith("buy_"))
async def on_buy_tariff(callback: CallbackQuery) -> None:
    code = callback.data.removeprefix("buy_")
    label, price = TARIFFS.get(code, ("1 месяц", 80))
    await callback.answer()
    back_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ К тарифам", callback_data="menu_buy")],
            [InlineKeyboardButton(text="🏠 В главное меню", callback_data="back_main")],
        ]
    )
    await callback.message.edit_text(
        f"🧾 <b>Выбран тариф:</b> {label}\n"
        f"💰 <b>Стоимость:</b> {price} ₽\n\n"
        "Оплата и выдача доступа будут оформлены на следующем шаге.",
        reply_markup=back_kb,
        parse_mode="HTML",
    )


@dp.callback_query(F.data == "menu_info")
async def on_menu_info(callback: CallbackQuery) -> None:
    await callback.answer()
    text = (
        "ℹ️ <b>Информация и документы</b>\n\n"
        "Здесь собраны актуальные правовые документы сервиса:"
    )
    await callback.message.edit_text(text, reply_markup=info_menu_keyboard(), parse_mode="HTML")


@dp.callback_query()
async def on_other_buttons(callback: CallbackQuery) -> None:
    await callback.answer()
    back_kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="back_main")]]
    )
    await callback.message.edit_text(
        "⚙️ Раздел в разработке. Нажмите <b>«Назад в меню»</b>, чтобы вернуться.",
        reply_markup=back_kb,
        parse_mode="HTML",
    )


async def main() -> None:
    init_db()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
