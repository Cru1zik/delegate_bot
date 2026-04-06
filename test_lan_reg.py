import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ConversationHandler, \
    filters, ContextTypes

from config import BOT_TOKEN
from languages import lang_manager

logging.basicConfig(level=logging.INFO)

# Состояния
LANG, NAME, BIRTH, PHONE = range(4)

# Глобальная переменная для хранения языка
user_lang = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор языка"""
    keyboard = [
        [InlineKeyboardButton("🇷🇺 Русский", callback_data="ru")],
        [InlineKeyboardButton("🇬🇧 English", callback_data="en")],
        [InlineKeyboardButton("🇹🇷 Татарча", callback_data="tt")],
    ]
    await update.message.reply_text(
        lang_manager.get('choose_language', 'ru'),
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return LANG


async def choose_lang(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор языка"""
    query = update.callback_query
    await query.answer()

    lang = query.data
    user_id = update.effective_user.id
    user_lang[user_id] = lang

    await query.message.reply_text(
        lang_manager.get('ask_name', lang),
        reply_markup=None
    )
    return NAME


async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение имени"""
    user_id = update.effective_user.id
    lang = user_lang.get(user_id, 'ru')

    context.user_data['name'] = update.message.text

    await update.message.reply_text(
        lang_manager.get('ask_birth', lang)
    )
    return BIRTH


async def get_birth(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение даты"""
    user_id = update.effective_user.id
    lang = user_lang.get(user_id, 'ru')

    context.user_data['birth'] = update.message.text

    await update.message.reply_text(
        lang_manager.get('ask_phone', lang)
    )
    return PHONE


async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение телефона и завершение"""
    user_id = update.effective_user.id
    lang = user_lang.get(user_id, 'ru')

    context.user_data['phone'] = update.message.text

    await update.message.reply_text(
        lang_manager.get('success', lang) + "\n" + lang_manager.get('welcome', lang)
    )
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отмена"""
    await update.message.reply_text("❌ Отменено")
    return ConversationHandler.END


def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            LANG: [CallbackQueryHandler(choose_lang, pattern='^(ru|en|tt)$')],
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            BIRTH: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_birth)],
            PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_phone)],
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )
    app.add_handler(conv)

    print("Бот запущен!")
    app.run_polling()


if __name__ == '__main__':
    main()