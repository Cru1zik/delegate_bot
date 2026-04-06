# test_bot.py
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

from config import BOT_TOKEN

logging.basicConfig(level=logging.INFO)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Старт"""
    keyboard = [
        [InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru")],
        [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")],
        [InlineKeyboardButton("🇹🇷 Татарча", callback_data="lang_tt")],
    ]
    await update.message.reply_text(
        "Выберите язык / Choose language / Тел сайлау:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка нажатия кнопки"""
    query = update.callback_query
    await query.answer()

    lang = query.data.split('_')[1]

    texts = {
        'ru': "Вы выбрали русский язык! Привет!",
        'en': "You chose English! Hello!",
        'tt': "Сез татар телен сайладыгыз! Сәлам!"
    }

    await query.edit_message_text(texts.get(lang, "Неизвестный язык"))


def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler, pattern="^lang_"))

    print("Бот запущен!")
    app.run_polling()


if __name__ == "__main__":
    main()