# simple_bot.py
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ConversationHandler, \
    filters, ContextTypes

from config import BOT_TOKEN
from simple_lang import start_lang, set_lang, get_name, get_birth, get_phone, cancel

logging.basicConfig(level=logging.INFO)

# Состояния
LANG, NAME, BIRTH, PHONE = range(4)


def main():
    app = Application.builder().token(BOT_TOKEN).build()

    # Конверсация для регистрации
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start_lang)],
        states={
            LANG: [CallbackQueryHandler(set_lang, pattern='^lang_')],
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            BIRTH: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_birth)],
            PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_phone)],
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )
    app.add_handler(conv_handler)

    print("Бот запущен!")
    app.run_polling()


if __name__ == '__main__':
    main()