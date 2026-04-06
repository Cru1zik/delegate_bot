import logging
import re
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ConversationHandler, \
    filters, ContextTypes

from config import BOT_TOKEN
from languages import lang_manager

logging.basicConfig(level=logging.INFO)

# Состояния
LANG, NAME, BIRTH, PHONE, EMAIL, CITY, WORK, EXP, PURPOSE, EXPECT, SOURCE, SOURCE_OTHER, CONSENT = range(13)

# Глобальная переменная для хранения языка
user_lang = {}


def validate_phone(phone):
    digits = re.sub(r'\D', '', phone)
    return len(digits) == 11 and digits.startswith('7')


def format_phone(phone):
    digits = re.sub(r'\D', '', phone)
    if digits.startswith('8'):
        digits = '7' + digits[1:]
    return f"+7{digits[1:]}" if digits.startswith('7') else phone


def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_date(date_str):
    pattern = r'^\d{2}\.\d{2}\.\d{4}$'
    if not re.match(pattern, date_str):
        return False
    try:
        datetime.strptime(date_str, '%d.%m.%Y')
        return True
    except ValueError:
        return False


def get_contact_keyboard(lang):
    """Клавиатура для отправки контакта"""
    button = KeyboardButton(lang_manager.get('button_send_contact', lang), request_contact=True)
    cancel = KeyboardButton(lang_manager.get('button_cancel', lang))
    return ReplyKeyboardMarkup([[button], [cancel]], resize_keyboard=True, one_time_keyboard=True)


def get_cancel_keyboard(lang):
    """Клавиатура с отменой"""
    return ReplyKeyboardMarkup([[KeyboardButton(lang_manager.get('button_cancel', lang))]], resize_keyboard=True)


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
        reply_markup=get_cancel_keyboard(lang)
    )
    return NAME


async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение имени"""
    user_id = update.effective_user.id
    lang = user_lang.get(user_id, 'ru')

    context.user_data['full_name'] = update.message.text

    await update.message.reply_text(
        lang_manager.get('ask_birth', lang),
        reply_markup=get_cancel_keyboard(lang)
    )
    return BIRTH


async def get_birth(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение даты рождения"""
    user_id = update.effective_user.id
    lang = user_lang.get(user_id, 'ru')

    date_str = update.message.text

    if not validate_date(date_str):
        await update.message.reply_text(
            lang_manager.get('error_date_format', lang),
            reply_markup=get_cancel_keyboard(lang)
        )
        return BIRTH

    context.user_data['birth_date'] = date_str

    await update.message.reply_text(
        lang_manager.get('ask_phone', lang),
        reply_markup=get_contact_keyboard(lang)
    )
    return PHONE


async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение телефона"""
    user_id = update.effective_user.id
    lang = user_lang.get(user_id, 'ru')

    if update.message.contact:
        phone = update.message.contact.phone_number
        formatted = format_phone(phone)
        context.user_data['phone'] = formatted
        await update.message.reply_text(
            f"✅ {lang_manager.get('phone_received', lang)}: {formatted}",
            reply_markup=get_cancel_keyboard(lang)
        )
    else:
        phone = update.message.text
        if not validate_phone(phone):
            await update.message.reply_text(
                lang_manager.get('error_phone_format', lang),
                reply_markup=get_contact_keyboard(lang)
            )
            return PHONE
        formatted = format_phone(phone)
        context.user_data['phone'] = formatted
        await update.message.reply_text(
            f"✅ {lang_manager.get('phone_received', lang)}: {formatted}",
            reply_markup=get_cancel_keyboard(lang)
        )

    await update.message.reply_text(
        lang_manager.get('ask_email', lang),
        reply_markup=get_cancel_keyboard(lang)
    )
    return EMAIL


async def get_email(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение email"""
    user_id = update.effective_user.id
    lang = user_lang.get(user_id, 'ru')

    email = update.message.text
    if not validate_email(email):
        await update.message.reply_text(
            lang_manager.get('error_email_format', lang),
            reply_markup=get_cancel_keyboard(lang)
        )
        return EMAIL

    context.user_data['email'] = email

    await update.message.reply_text(
        lang_manager.get('ask_city', lang),
        reply_markup=get_cancel_keyboard(lang)
    )
    return CITY


async def get_city(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение города"""
    user_id = update.effective_user.id
    lang = user_lang.get(user_id, 'ru')

    context.user_data['city'] = update.message.text

    await update.message.reply_text(
        lang_manager.get('ask_work', lang),
        reply_markup=get_cancel_keyboard(lang)
    )
    return WORK


async def get_work(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение места работы/учёбы"""
    user_id = update.effective_user.id
    lang = user_lang.get(user_id, 'ru')

    context.user_data['work'] = update.message.text

    await update.message.reply_text(
        lang_manager.get('ask_exp', lang),
        reply_markup=get_cancel_keyboard(lang)
    )
    return EXP


async def get_exp(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение опыта работы"""
    user_id = update.effective_user.id
    lang = user_lang.get(user_id, 'ru')

    context.user_data['exp'] = update.message.text

    await update.message.reply_text(
        lang_manager.get('ask_purpose', lang),
        reply_markup=get_cancel_keyboard(lang)
    )
    return PURPOSE


async def get_purpose(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение цели (пока просто текст)"""
    user_id = update.effective_user.id
    lang = user_lang.get(user_id, 'ru')

    context.user_data['purpose'] = update.message.text

    await update.message.reply_text(
        lang_manager.get('ask_expect', lang),
        reply_markup=get_cancel_keyboard(lang)
    )
    return EXPECT


async def get_expect(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение ожиданий"""
    user_id = update.effective_user.id
    lang = user_lang.get(user_id, 'ru')

    context.user_data['expect'] = update.message.text

    await update.message.reply_text(
        lang_manager.get('ask_source', lang),
        reply_markup=get_cancel_keyboard(lang)
    )
    return SOURCE


async def get_source(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение источника"""
    user_id = update.effective_user.id
    lang = user_lang.get(user_id, 'ru')

    context.user_data['source'] = update.message.text

    await update.message.reply_text(
        lang_manager.get('ask_consent', lang),
        reply_markup=get_cancel_keyboard(lang)
    )
    return CONSENT


async def get_consent(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Согласие и завершение"""
    user_id = update.effective_user.id
    lang = user_lang.get(user_id, 'ru')

    consent = update.message.text.lower()
    if consent not in ['да', 'yes', 'д', 'y', 'әйе', 'е']:
        await update.message.reply_text(
            lang_manager.get('error_consent', lang),
            reply_markup=get_cancel_keyboard(lang)
        )
        return CONSENT

    # Показываем все данные
    data = (
        f"ФИО: {context.user_data.get('full_name')}\n"
        f"Дата: {context.user_data.get('birth_date')}\n"
        f"Телефон: {context.user_data.get('phone')}\n"
        f"Email: {context.user_data.get('email')}\n"
        f"Город: {context.user_data.get('city')}\n"
        f"Место: {context.user_data.get('work')}\n"
        f"Опыт: {context.user_data.get('exp')}\n"
        f"Цель: {context.user_data.get('purpose')}\n"
        f"Ожидания: {context.user_data.get('expect')}\n"
        f"Источник: {context.user_data.get('source')}"
    )

    await update.message.reply_text(
        lang_manager.get('success', lang) + "\n\n" + data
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
            PHONE: [
                MessageHandler(filters.CONTACT, get_phone),
                MessageHandler(filters.TEXT & ~filters.COMMAND, get_phone)
            ],
            EMAIL: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_email)],
            CITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_city)],
            WORK: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_work)],
            EXP: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_exp)],
            PURPOSE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_purpose)],
            EXPECT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_expect)],
            SOURCE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_source)],
            CONSENT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_consent)],
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )
    app.add_handler(conv)

    print("Бот запущен!")
    app.run_polling()


if __name__ == '__main__':
    main()