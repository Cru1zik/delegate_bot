# languages_menu.py
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup
from telegram.ext import ContextTypes

from languages import lang_manager
from constants import FULL_NAME
from keyboards import get_cancel_keyboard, get_main_keyboard, get_limited_keyboard
from database import Session, Participant
from config import ADMIN_IDS

logger = logging.getLogger(__name__)

# Хранилище языка (своё для этого модуля)
user_language = {}


def get_user_lang(user_id):
    return user_language.get(user_id, 'ru')


async def languages_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Меню выбора языка"""
    if update.callback_query:
        query = update.callback_query
        await query.answer()
        message = query.message
    else:
        message = update.message

    user_id = update.effective_user.id
    current_lang = get_user_lang(user_id)

    keyboard = [
        [InlineKeyboardButton(
            lang_manager.get_text('lang_ru', current_lang),
            callback_data="change_lang_ru"
        )],
        [InlineKeyboardButton(
            lang_manager.get_text('lang_en', current_lang),
            callback_data="change_lang_en"
        )],
        [InlineKeyboardButton(
            lang_manager.get_text('lang_tt', current_lang),
            callback_data="change_lang_tt"
        )],
        [InlineKeyboardButton(
            lang_manager.get_text('button_back', current_lang),
            callback_data="back_to_main"
        )]
    ]

    await message.reply_text(
        lang_manager.get_text('choose_language', current_lang),
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def change_language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Смена языка"""
    query = update.callback_query
    await query.answer()

    lang = query.data.split('_')[2]
    user_id = update.effective_user.id

    # Обновляем язык в хранилище
    user_language[user_id] = lang

    # Обновляем язык в БД
    db = Session()
    try:
        participant = db.query(Participant).filter_by(user_id=user_id).first()
        if participant:
            participant.language = lang
            db.commit()
    finally:
        db.close()

    # Проверяем статус пользователя
    is_admin = user_id in ADMIN_IDS
    is_approved = False

    db = Session()
    try:
        participant = db.query(Participant).filter_by(user_id=user_id).first()
        if participant:
            is_approved = participant.status == 'approved'
    finally:
        db.close()

    # Показываем правильное меню на новом языке
    if is_approved:
        await query.message.reply_text(
            lang_manager.get_text('language_changed', lang),
            reply_markup=get_main_keyboard(is_admin, lang)
        )
    else:
        await query.message.reply_text(
            lang_manager.get_text('language_changed', lang),
            reply_markup=get_limited_keyboard(lang)
        )

    # Удаляем старое сообщение с выбором языка
    try:
        await query.message.delete()
    except:
        pass


async def set_language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Установка языка при регистрации"""
    query = update.callback_query
    await query.answer()

    # Получаем язык из callback_data
    # Может быть как 'ru', так и 'lang_ru'
    data = query.data
    if data.startswith('lang_'):
        lang = data.split('_')[1]
    else:
        lang = data

    user_id = update.effective_user.id

    # Сохраняем язык
    user_language[user_id] = lang

    await query.message.reply_text(
        "📝 Введите ваше ФИО:",
        reply_markup=ReplyKeyboardMarkup([["❌ Отмена"]], resize_keyboard=True)
    )
    return FULL_NAME


async def back_to_main(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Возврат в главное меню"""
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    is_admin = user_id in ADMIN_IDS
    lang = get_user_lang(user_id)

    await query.message.reply_text(
        "Главное меню:",
        reply_markup=get_main_keyboard(is_admin, lang)
    )

    try:
        await query.message.delete()
    except:
        pass