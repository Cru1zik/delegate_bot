# ultra_test.py
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from config import BOT_TOKEN

logging.basicConfig(level=logging.INFO)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Старт - отправляем кнопки"""
    print("=== start вызван ===")
    print(f"Пользователь: {update.effective_user.id}")

    keyboard = [
        [InlineKeyboardButton("Русский", callback_data="ru")],
        [InlineKeyboardButton("English", callback_data="en")],
        [InlineKeyboardButton("Татарча", callback_data="tt")],
    ]

    await update.message.reply_text(
        "Выберите язык:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    print("Кнопки отправлены")


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка нажатия"""
    query = update.callback_query
    await query.answer()

    lang = query.data
    print(f"Нажата кнопка: {lang}")

    await query.edit_message_text(f"Вы выбрали: {lang}")


def main():
    print("Создаём приложение...")
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler, pattern="^[a-z]+$"))

    print("Бот запущен!")
    app.run_polling()


if __name__ == "__main__":
    main()