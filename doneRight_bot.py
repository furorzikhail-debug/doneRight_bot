import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
import json
import os
import httpx

# ===== НАСТРОЙКИ =====
# ВСТАВЬ СВОЙ ТОКЕН (получи новый через @BotFather, если этот скомпрометирован)
TOKEN = "8952619354:AAESpBNkX_6Tj7aTbvUcKzg84zdQkz1AHwY"

# ПРОКСИ ДЛЯ KARING (если используешь)
PROXY_URL = "socks5://127.0.0.1:7890"  # если не работает, попробуй 1080
USE_PROXY = False  # поставь True, если нужен прокси

logging.basicConfig(level=logging.INFO)

# ===== БАЗА ДАННЫХ (просто файл) =====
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

# ===== КОМАНДЫ =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await update.message.reply_text(
        f"👋 Привет, {user.first_name}!\n\n"
        "Я — **DoneRight Bot** — твой помощник для заказа мастеров.\n\n"
        "Доступные команды:\n"
        "/order — Оставить заявку на мастера\n"
        "/masters — Посмотреть список мастеров\n"
        "/help — Помощь\n"
        "/contact — Связаться с нами",
        parse_mode="Markdown"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 **Справка:**\n\n"
        "/order — Оставить заявку на мастера (сантехник, электрик, клининг и др.)\n"
        "/masters — Посмотреть список доступных мастеров\n"
        "/contact — Связаться с поддержкой\n\n"
        "Если не знаешь, что выбрать — просто напиши нам!",
        parse_mode="Markdown"
    )

async def contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📞 **Связаться с нами:**\n\n"
        "Напишите нам на почту: doneRight@example.com\n"
        "Или позвоните: +7 (XXX) XXX-XX-XX\n\n"
        "Мы работаем 24/7!",
        parse_mode="Markdown"
    )

async def order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🔧 Сантехник", callback_data="santeh")],
        [InlineKeyboardButton("⚡ Электрик", callback_data="elektrik")],
        [InlineKeyboardButton("🧹 Клининг", callback_data="cleaning")],
        [InlineKeyboardButton("🔨 Строитель", callback_data="stroitel")],
        [InlineKeyboardButton("📦 Грузчик", callback_data="gruzchik")],
        [InlineKeyboardButton("❓ Другое", callback_data="other")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "🔨 **Кто вам нужен?**\n\nВыберите категорию мастера:",
        parse_mode="Markdown",
        reply_markup=reply_markup
    )

async def masters(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Пример списка мастеров
    masters_list = [
        "👨‍🔧 **Алексей** — сантехник, 5 лет опыта, ⭐ 4.9",
        "👨‍🔧 **Михаил** — электрик, 12 лет опыта, ⭐ 4.8",
        "👩‍🔧 **Елена** — клининг, 8 лет опыта, ⭐ 5.0",
        "👨‍🔧 **Дмитрий** — строитель, 10 лет опыта, ⭐ 4.7"
    ]
    
    text = "👷 **Наши мастера:**\n\n" + "\n".join(masters_list)
    await update.message.reply_text(text, parse_mode="Markdown")

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    category = query.data
    categories = {
        "santeh": "сантехник",
        "elektrik": "электрик",
        "cleaning": "клининг",
        "stroitel": "строитель",
        "gruzchik": "грузчик",
        "other": "другое"
    }
    
    # Сохраняем заявку в контексте
    context.user_data['order_category'] = category
    context.user_data['order_step'] = 'description'
    
    await query.edit_message_text(
        f"✅ Вы выбрали: **{categories.get(category, 'другое')}**\n\n"
        "✍️ Теперь напишите, что именно нужно сделать, и укажите адрес.\n\n"
        "Пример: *Нужно починить кран на кухне, ул. Ленина 5, кв. 12*",
        parse_mode="Markdown"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Если человек в процессе заказа
    if context.user_data.get('order_step') == 'description':
        description = update.message.text
        user = update.effective_user
        
        # Сохраняем заявку
        order = {
            "user_id": user.id,
            "username": user.username or "без username",
            "category": context.user_data.get('order_category', 'unknown'),
            "description": description,
            "date": str(update.message.date)
        }
        
        orders = load_orders()
        orders.append(order)
        save_orders(orders)
        
        context.user_data['order_step'] = None
        
        await update.message.reply_text(
            "✅ **Заявка принята!**\n\n"
            "Мы свяжемся с вами в ближайшее время.\n"
            "Спасибо, что выбрали DoneRight! 🙌",
            parse_mode="Markdown"
        )
    else:
        await update.message.reply_text(
            "🤔 Я не понял ваш запрос.\n"
            "Используйте команды из меню или напишите /help"
        )

# ===== ЗАПУСК =====
def main():
    print("🤖 Бот DoneRight запускается...")
    
    # Создаём приложение с прокси или без
    if USE_PROXY:
        application = Application.builder().token(TOKEN).http_client(
            httpx.AsyncClient(proxies=PROXY_URL)
        ).build()
    else:
        application = Application.builder().token(TOKEN).build()
    
    # Команды
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("contact", contact))
    application.add_handler(CommandHandler("order", order))
    application.add_handler(CommandHandler("masters", masters))
    
    # Обработчики кнопок
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # Обработчик текста
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("✅ Бот готов! Нажми Ctrl+C для остановки.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()