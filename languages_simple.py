import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)

LANGUAGE_CHOICE = 99


async def start_language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор языка"""
    keyboard = [
        [InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru")],
        [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")],
        [InlineKeyboardButton("🇹🇷 Татарча", callback_data="lang_tt")]
    ]

    await update.message.reply_text(
        "🌐 Выберите язык:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return LANGUAGE_CHOICE


async def choose_language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора языка и запуск регистрации"""
    query = update.callback_query
    await query.answer()

    lang = query.data.split('_')[1]
    context.user_data['language'] = lang

    # Запускаем регистрацию
    from registration import reg_start
    return await reg_start(update, context)