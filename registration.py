import logging
import re
from datetime import datetime
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode
from telegram.ext import ContextTypes, ConversationHandler
from languages_menu import get_user_lang

from database import Session, Participant, Activity
from keyboards import (
    get_cancel_keyboard, get_purpose_keyboard, get_source_keyboard,
    get_contact_keyboard, get_start_keyboard, get_main_keyboard, get_limited_keyboard
)
from languages import lang_manager
from config import ADMIN_IDS
from languages_menu import get_user_lang
from utils import validate_date, validate_phone, validate_email, format_phone
from constants import FULL_NAME, BIRTH_DATE, PHONE, EMAIL, CITY, WORK_PLACE, EXPERIENCE, PURPOSE, \
    EXPECTATION, SOURCE

logger = logging.getLogger(__name__)


async def start_registration(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начало регистрации"""
    user_id = update.effective_user.id
    lang = get_user_lang(user_id)

    await update.message.reply_text(
        "📝 Отлично, давай зарегистрируемся!\n\nВведите ваше ФИО:",
        reply_markup=ReplyKeyboardMarkup([[lang_manager.get_text('button_cancel', lang)]], resize_keyboard=True)
    )
    return FULL_NAME


async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение ФИО"""
    user_id = update.effective_user.id
    lang = get_user_lang(user_id)

    context.user_data['full_name'] = update.message.text

    await update.message.reply_text(
        "📅 Введите дату рождения (ДД.ММ.ГГГГ):",
        reply_markup=ReplyKeyboardMarkup([[lang_manager.get_text('button_cancel', lang)]], resize_keyboard=True)
    )
    return BIRTH_DATE


async def get_birth(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение даты рождения"""
    user_id = update.effective_user.id
    lang = get_user_lang(user_id)

    date_str = update.message.text
    if not validate_date(date_str):
        await update.message.reply_text(
            "❌ Неверный формат. Используйте ДД.ММ.ГГГГ",
            reply_markup=ReplyKeyboardMarkup([[lang_manager.get_text('button_cancel', lang)]], resize_keyboard=True)
        )
        return BIRTH_DATE

    context.user_data['birth_date'] = date_str

    await update.message.reply_text(
        "📱 Отправьте номер телефона (кнопка ниже) или введите +79999999999:",
        reply_markup=get_contact_keyboard(lang)
    )
    return PHONE


async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение телефона"""
    user_id = update.effective_user.id
    lang = get_user_lang(user_id)

    if update.message.contact:
        phone = update.message.contact.phone_number
        formatted = format_phone(phone)
        context.user_data['phone'] = formatted
        await update.message.reply_text(
            f"✅ Номер получен: {formatted}",
            reply_markup=ReplyKeyboardMarkup([[lang_manager.get_text('button_cancel', lang)]], resize_keyboard=True)
        )
    else:
        phone = update.message.text
        if not validate_phone(phone):
            await update.message.reply_text(
                "❌ Неверный формат. Используйте +79999999999",
                reply_markup=get_contact_keyboard(lang)
            )
            return PHONE
        formatted = format_phone(phone)
        context.user_data['phone'] = formatted
        await update.message.reply_text(
            f"✅ Номер принят: {formatted}",
            reply_markup=ReplyKeyboardMarkup([[lang_manager.get_text('button_cancel', lang)]], resize_keyboard=True)
        )

    await update.message.reply_text(
        "📧 Введите ваш email:",
        reply_markup=ReplyKeyboardMarkup([[lang_manager.get_text('button_cancel', lang)]], resize_keyboard=True)
    )
    return EMAIL


async def get_email(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение email"""
    user_id = update.effective_user.id
    lang = get_user_lang(user_id)

    email = update.message.text
    if not validate_email(email):
        await update.message.reply_text(
            "❌ Неверный формат email",
            reply_markup=ReplyKeyboardMarkup([[lang_manager.get_text('button_cancel', lang)]], resize_keyboard=True)
        )
        return EMAIL

    context.user_data['email'] = email

    await update.message.reply_text(
        "🏙 Введите ваш город:",
        reply_markup=ReplyKeyboardMarkup([[lang_manager.get_text('button_cancel', lang)]], resize_keyboard=True)
    )
    return CITY


async def get_city(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение города"""
    user_id = update.effective_user.id
    lang = get_user_lang(user_id)

    context.user_data['city'] = update.message.text

    await update.message.reply_text(
        "🏢 Место учёбы или работы:",
        reply_markup=ReplyKeyboardMarkup([[lang_manager.get_text('button_cancel', lang)]], resize_keyboard=True)
    )
    return WORK_PLACE


async def get_work_place(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение места работы/учёбы"""
    user_id = update.effective_user.id
    lang = get_user_lang(user_id)

    context.user_data['work_place'] = update.message.text

    await update.message.reply_text(
        "📝 Кратко об опыте работы (2-3 предложения):",
        reply_markup=ReplyKeyboardMarkup([[lang_manager.get_text('button_cancel', lang)]], resize_keyboard=True)
    )
    return EXPERIENCE


async def get_experience(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение опыта работы"""
    user_id = update.effective_user.id
    lang = get_user_lang(user_id)

    context.user_data['experience'] = update.message.text

    await update.message.reply_text(
        "🎯 Зачем вы пришли на форум?",
        reply_markup=get_purpose_keyboard(lang)
    )
    return PURPOSE

async def get_purpose(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение цели"""
    user_id = update.effective_user.id
    lang = get_user_lang(user_id)

    context.user_data['purpose'] = update.message.text

    await update.message.reply_text(
        "💭 Какие у вас ожидания от форума?",
        reply_markup=ReplyKeyboardMarkup([[lang_manager.get_text('button_cancel', lang)]], resize_keyboard=True)
    )
    return EXPECTATION


async def get_expectations(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение ожиданий"""
    user_id = update.effective_user.id
    lang = get_user_lang(user_id)

    context.user_data['expectations'] = update.message.text

    await update.message.reply_text(
        "📢 Откуда вы узнали про форум?",
        reply_markup=get_source_keyboard(lang)
    )
    return SOURCE


async def get_source(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение источника и сохранение"""
    user_id = update.effective_user.id
    lang = get_user_lang(user_id)  # Исправлено

    context.user_data['source'] = update.message.text

    user = update.effective_user
    db = Session()
    try:
        existing = db.query(Participant).filter_by(user_id=user.id).first()
        if existing:
            await update.message.reply_text(
                "❌ Вы уже зарегистрированы!",
                reply_markup=get_limited_keyboard(lang)
            )
            return ConversationHandler.END

        participant = Participant(
            user_id=user.id,
            username=user.username,
            full_name=context.user_data.get('full_name'),
            birth_date=context.user_data.get('birth_date'),
            phone=context.user_data.get('phone'),
            email=context.user_data.get('email'),
            city=context.user_data.get('city'),
            work_place=context.user_data.get('work_place'),
            experience=context.user_data.get('experience'),
            purpose=context.user_data.get('purpose'),
            expectations=context.user_data.get('expectations'),
            source=context.user_data.get('source'),
            source_other=context.user_data.get('source_other'),
            consent=True,
            language=lang,
            status='pending'
        )
        db.add(participant)
        db.commit()

        activity = Activity(
            participant_id=participant.id,
            action='registration'
        )
        db.add(activity)
        db.commit()

        await update.message.reply_text(
            "✅ Регистрация завершена!",
            parse_mode=ParseMode.HTML,
            reply_markup=get_limited_keyboard(lang)
        )

        for admin_id in ADMIN_IDS:
            try:
                await context.bot.send_message(
                    admin_id,
                    f"🆕 Новая заявка!\n👤 {participant.full_name}"
                )
            except:
                pass

    except Exception as e:
        logger.error(f"Ошибка: {e}")
        await update.message.reply_text("❌ Ошибка регистрации")
    finally:
        db.close()
        context.user_data.clear()

    return ConversationHandler.END