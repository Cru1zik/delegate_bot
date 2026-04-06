import logging

from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes

from database import Session
from keyboards import get_language_keyboard

logger = logging.getLogger(__name__)

async def languages_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if update.callback_query:
        query = update.callback_query
        await query.answer()
        message = query.message
    else:
        message = update.message

    text = (
        "🌐 Выбор языка / Language / Тел сайлау\n\n"
        "🚧 ФУНКЦИЯ В РАЗРАБОТКЕ 🚧\n\n"
        "🇷🇺 Русский - скоро будет доступен\n"
        "🇬🇧 English - coming soon\n"
        "🇹🇷 Татарча - якында булачак\n\n"
        "Выберите язык из меню ниже:"
    )

    await message.reply_text(
        text,
        reply_markup=get_language_keyboard()
    )

async def language_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    await query.edit_message_text(
        "🚧 Функция смены языка в разработке.\n"
        "Скоро вы сможете пользоваться ботом на разных языках!",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")
        ]])
    )