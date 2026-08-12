import logging
from aiogram import Bot, Dispatcher, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
import json
import os

# ===== НАСТРОЙКИ =====
TOKEN = os.getenv("TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", 0))

logging.basicConfig(level=logging.INFO)

# ===== БАЗА ДАННЫХ =====
DATA_FILE = "orders.json"

def load_orders():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []

def save_orders(orders):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)

# ===== СОЗДАЁМ БОТА =====
bot = Bot(token=TOKEN)
dp = Dispatcher()

# ===== ОБРАБОТЧИКИ =====
@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer(
        f"👋 Привет, {message.from_user.first_name}!\n\n"
        "Я — **DoneRight Bot** — твой помощник для заказа мастеров.\n\n"
        "Доступные команды:\n"
        "/order — Оставить заявку на мастера\n"
        "/masters — Посмотреть список мастеров\n"
        "/help — Помощь\n"
        "/contact — Связаться с нами",
        parse_mode="Markdown"
    )

@dp.message(Command("help"))
async def help_command(message: types.Message):
    await message.answer(
        "📖 **Справка:**\n\n"
        "/order — Оставить заявку на мастера\n"
        "/masters — Список доступных мастеров\n"
        "/contact — Связаться с поддержкой",
        parse_mode="Markdown"
    )

@dp.message(Command("contact"))
async def contact(message: types.Message):
    await message.answer(
        "📞 **Связаться с нами:**\n\n"
        "Email: doneRight@example.com\n"
        "Телефон: +7 (XXX) XXX-XX-XX",
        parse_mode="Markdown"
    )

@dp.message(Command("order"))
async def order(message: types.Message):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔧 Сантехник", callback_data="santeh")],
        [InlineKeyboardButton(text="⚡ Электрик", callback_data="elektrik")],
        [InlineKeyboardButton(text="🧹 Клининг", callback_data="cleaning")],
        [InlineKeyboardButton(text="🔨 Строитель", callback_data="stroitel")],
        [InlineKeyboardButton(text="📦 Грузчик", callback_data="gruzchik")],
        [InlineKeyboardButton(text="❓ Другое", callback_data="other")]
    ])
    await message.answer("🔨 **Кто вам нужен?**", parse_mode="Markdown", reply_markup=keyboard)

@dp.message(Command("masters"))
async def masters(message: types.Message):
    masters_list = [
        "👨‍🔧 **Алексей** — сантехник, 5 лет, ⭐ 4.9",
        "👨‍🔧 **Михаил** — электрик, 12 лет, ⭐ 4.8",
        "👩‍🔧 **Елена** — клининг, 8 лет, ⭐ 5.0",
        "👨‍🔧 **Дмитрий** — строитель, 10 лет, ⭐ 4.7"
    ]
    text = "👷 **Наши мастера:**\n\n" + "\n".join(masters_list)
    await message.answer(text, parse_mode="Markdown")

@dp.callback_query()
async def button_callback(callback: types.CallbackQuery):
    await callback.answer()
    
    categories = {
        "santeh": "сантехник",
        "elektrik": "электрик",
        "cleaning": "клининг",
        "stroitel": "строитель",
        "gruzchik": "грузчик",
        "other": "другое"
    }
    
    await callback.message.edit_text(
        f"✅ Вы выбрали: **{categories.get(callback.data, 'другое')}**\n\n"
        "✍️ Напишите, что нужно сделать и адрес:",
        parse_mode="Markdown"
    )

@dp.message()
async def handle_message(message: types.Message):
    if message.text and not message.text.startswith('/'):
        order = {
            "user_id": message.from_user.id,
            "username": message.from_user.username or "без username",
            "description": message.text,
            "date": str(message.date)
        }
        orders = load_orders()
        orders.append(order)
        save_orders(orders)
        
        if ADMIN_ID:
            await bot.send_message(
                chat_id=ADMIN_ID,
                text=(
                    f"🔔 **НОВАЯ ЗАЯВКА!**\n\n"
                    f"👤 Пользователь: @{order['username']}\n"
                    f"🆔 ID: {order['user_id']}\n"
                    f"📝 Описание:\n{order['description']}\n"
                    f"📅 Время: {order['date']}"
                ),
                parse_mode="Markdown"
            )
        
        await message.answer(
            "✅ **Заявка принята!**\n\n"
            "Мы свяжемся с вами скоро.\n"
            "Спасибо, что выбрали DoneRight! 🙌",
            parse_mode="Markdown"
        )

# ===== ЗАПУСК =====
async def main():
    print("🤖 Бот DoneRight запускается...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
