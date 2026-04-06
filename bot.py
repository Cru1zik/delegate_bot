#!/usr/bin/env python
# -*- coding: utf-8 -*-

import logging
import sys
import os
import asyncio
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.constants import ParseMode
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    ConversationHandler, filters, ContextTypes
)

from config import BOT_TOKEN, ADMIN_IDS
from logging_config import setup_logging
from database import Session, Participant, Activity
from keyboards import (
    get_main_keyboard, get_cancel_keyboard, get_start_keyboard,
    get_purpose_keyboard, get_source_keyboard,
    get_admin_keyboard, get_limited_keyboard, get_contact_keyboard
)
from languages import lang_manager
from languages_menu import get_user_lang, set_language, languages_menu, change_language, back_to_main
from constants import (
    LANG, START_MENU, FULL_NAME, BIRTH_DATE, PHONE, EMAIL, CITY,
    WORK_PLACE, EXPERIENCE, PURPOSE, EXPECTATION, SOURCE,
    DELETE_WAIT_ID, DELETE_CONFIRM, TASK_TITLE, TASK_DESC,
    TASK_POINTS, TASK_DEADLINE, TASK_SELECT, TASK_ANSWER
)

from registration import (
    start_registration, get_name, get_birth, get_phone, get_email,
    get_city, get_work_place, get_experience, get_purpose,
    get_expectations, get_source
)
from tasks.user_tasks import user_tasks_menu, user_task_start, user_task_submit
from tasks.admin_tasks import (
    tasks_admin_menu, task_create_start, task_create_title,
    task_create_desc, task_create_points, task_create_deadline,
    task_list, task_view
)
from tasks.scoring import (
    review_submissions, review_task_select, review_submission,
    download_file, review_accept, review_reject, task_stats
)
from moderation import (
    moderation_menu, mod_pending_list, mod_approve, mod_reject,
    mod_approved_list, mod_rejected_list
)
from broadcasts import broadcasts_menu
from excel_export import export_to_excel
from bot_control import (
    bot_control_menu, admin_restart_confirm, admin_restart_execute,
    admin_logs, admin_logs_download
)
from admin import (
    admin_participants_list, admin_back, admin_panel, admin_stats,
    admin_activity, admin_delete_by_id, admin_delete_cancel,
    admin_delete_select, admin_delete_menu, admin_delete_confirm,
    admin_delete_by_id_process, admin_delete_select_confirm, get_admin_keyboard
)

logger = setup_logging()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начало - проверка статуса пользователя"""
    user_id = update.effective_user.id
    db = Session()
    try:
        participant = db.query(Participant).filter_by(user_id=user_id).first()

        if participant:
            lang = get_user_lang(user_id)

            if participant.status == 'pending':
                await update.message.reply_text(
                    "⏳ Ваша заявка на рассмотрении.",
                    reply_markup=get_limited_keyboard(lang)
                )
            elif participant.status == 'approved':
                await update.message.reply_text(
                    f"С возвращением, {participant.full_name}! 👋",
                    reply_markup=get_main_keyboard(user_id in ADMIN_IDS, lang)
                )
            else:
                await update.message.reply_text(
                    "❌ Ваша заявка отклонена.",
                    reply_markup=get_start_keyboard(lang)
                )
            return ConversationHandler.END

        keyboard = [
            [InlineKeyboardButton("🇷🇺 Русский", callback_data="ru")],
            [InlineKeyboardButton("🇬🇧 English", callback_data="en")],
            [InlineKeyboardButton("🇹🇷 Татарча", callback_data="tt")],
        ]
        await update.message.reply_text(
            "🌐 Выберите язык:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return LANG

    finally:
        db.close()


async def choose_lang(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор языка"""
    query = update.callback_query
    await query.answer()

    # Получаем язык
    data = query.data
    if data.startswith('lang_'):
        lang = data.split('_')[1]
    else:
        lang = data

    user_id = update.effective_user.id

    # Сохраняем язык
    from languages_menu import user_language
    user_language[user_id] = lang

    # Проверяем, зарегистрирован ли пользователь
    db = Session()
    try:
        participant = db.query(Participant).filter_by(user_id=user_id).first()
        if participant:
            # Если зарегистрирован, показываем соответствующее меню
            if participant.status == 'pending':
                await query.message.reply_text(
                    "⏳ Ваша заявка на рассмотрении.",
                    reply_markup=get_limited_keyboard(lang)
                )
            elif participant.status == 'approved':
                await query.message.reply_text(
                    f"С возвращением, {participant.full_name}! 👋",
                    reply_markup=get_main_keyboard(user_id in ADMIN_IDS, lang)
                )
            else:
                await query.message.reply_text(
                    "❌ Ваша заявка отклонена.",
                    reply_markup=get_start_keyboard(lang)
                )
            return ConversationHandler.END
    finally:
        db.close()

    # Новый пользователь - показываем начальное меню
    await query.message.reply_text(
        lang_manager.get_text('welcome', lang),
        reply_markup=get_start_keyboard(lang)
    )
    return ConversationHandler.END


async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await update.message.reply_text("❌ Нет доступа")
        return
    lang = get_user_lang(user_id)
    await update.message.reply_text(
        "⚙️ <b>Админ панель</b>\n\nВыберите действие:",
        parse_mode=ParseMode.HTML,
        reply_markup=get_admin_keyboard(lang)
    )


async def handle_start_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка кнопок начального меню (только до регистрации)"""
    text = update.message.text
    user_id = update.effective_user.id

    # Проверяем, зарегистрирован ли пользователь
    db = Session()
    try:
        participant = db.query(Participant).filter_by(user_id=user_id).first()
        if participant:
            # Если зарегистрирован, передаём управление дальше
            return
    finally:
        db.close()

    lang = get_user_lang(user_id)

    if text == lang_manager.get_text('register_btn', lang):
        return await start_registration(update, context)
    elif text == lang_manager.get_text('about_forum_btn', lang):
        await update.message.reply_text(
            lang_manager.get_text('about_forum_text', lang),
            reply_markup=get_start_keyboard(lang)
        )
    elif text == lang_manager.get_text('ask_question_btn', lang):
        await update.message.reply_text(
            "📝 Напишите ваш вопрос:",
            reply_markup=ReplyKeyboardMarkup([[lang_manager.get_text('button_cancel', lang)]], resize_keyboard=True)
        )
        context.user_data['waiting_for_question'] = True
    else:
        if context.user_data.get('waiting_for_question'):
            for admin_id in ADMIN_IDS:
                try:
                    await context.bot.send_message(
                        admin_id,
                        f"❓ Новый вопрос!\n👤 ID: {user_id}\n📝 {text}"
                    )
                except:
                    pass
            await update.message.reply_text(
                lang_manager.get_text('question_sent', lang),
                reply_markup=get_start_keyboard(lang)
            )
            context.user_data['waiting_for_question'] = False


async def my_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Просмотр анкеты"""
    user_id = update.effective_user.id
    db = Session()
    try:
        participant = db.query(Participant).filter_by(user_id=user_id).first()
        if not participant:
            await update.message.reply_text("❌ Вы не зарегистрированы")
            return

        lang = participant.language or 'ru'

        status_text = {
            'pending': '⏳ На рассмотрении',
            'approved': '✅ Одобрено',
            'rejected': '❌ Отклонено'
        }

        text = (
            f"📋 Ваша анкета\n\n"
            f"ФИО: {participant.full_name}\n"
            f"Дата рождения: {participant.birth_date}\n"
            f"Телефон: {participant.phone}\n"
            f"Email: {participant.email}\n"
            f"Город: {participant.city}\n"
            f"Статус: {status_text.get(participant.status, 'Неизвестно')}\n"
            f"Язык: {lang}"
        )

        # Показываем правильное меню в зависимости от статуса
        if participant.status == 'approved':
            await update.message.reply_text(
                text,
                reply_markup=get_main_keyboard(user_id in ADMIN_IDS, lang)
            )
        else:
            await update.message.reply_text(
                text,
                reply_markup=get_limited_keyboard(lang)
            )

    finally:
        db.close()


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка сообщений из меню"""
    text = update.message.text
    user_id = update.effective_user.id
    is_admin = user_id in ADMIN_IDS

    print(f"=== handle_message ===")
    print(f"Текст: {text}")
    print(f"user_id: {user_id}")

    db = Session()
    try:
        participant = db.query(Participant).filter_by(user_id=user_id).first()
        if not participant:
            print("Участник не найден")
            await update.message.reply_text(
                "❌ Сначала зарегистрируйтесь через /start",
                reply_markup=get_start_keyboard('ru')
            )
            return

        lang = participant.language or 'ru'
        print(f"Статус: {participant.status}")
        print(f"Язык: {lang}")

        # Если статус не approved – показываем ограниченное меню
        if participant.status != 'approved':
            print("Статус не approved")
            if text == "📋 Моя анкета":
                await my_profile(update, context)
            elif text == "🌐 Язык":
                await languages_menu(update, context)
            else:
                print(f"Неизвестная кнопка для неодобренного: {text}")
                await update.message.reply_text(
                    "⏳ Ваша заявка на рассмотрении. Функции станут доступны после одобрения.",
                    reply_markup=get_limited_keyboard(lang)
                )
            return

        # Для одобренных пользователей
        print("Статус approved")

        # Сравниваем с текстами кнопок
        menu_my_profile = lang_manager.get_text('menu_my_profile', lang)
        menu_tasks = lang_manager.get_text('menu_tasks', lang)
        #menu_language = lang_manager.get_text('menu_language', lang)
        menu_broadcasts = lang_manager.get_text('menu_broadcasts', lang)
        menu_admin_panel = lang_manager.get_text('menu_admin_panel', lang)

        print(f"menu_my_profile: {menu_my_profile}")
        print(f"menu_tasks: {menu_tasks}")
        #print(f"menu_language: {menu_language}")
        print(f"menu_broadcasts: {menu_broadcasts}")

        if text == menu_my_profile:
            await my_profile(update, context)
        elif text == menu_tasks:
            await user_tasks_menu(update, context)
        #elif text == menu_language:
        #    await languages_menu(update, context)
        elif text == menu_broadcasts:
            await broadcasts_menu(update, context)
        elif text == menu_admin_panel and is_admin:
            await admin_panel(update, context)
        else:
            print(f"Неизвестная кнопка: {text}")
            await update.message.reply_text(
                lang_manager.get_text('error_choice', lang),
                reply_markup=get_main_keyboard(is_admin, lang)
            )
    finally:
        db.close()

async def languages_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        query = update.callback_query
        await query.answer()
        message = query.message
    else:
        message = update.message

    keyboard = [
        [InlineKeyboardButton("🇷🇺 Русский", callback_data="change_lang_ru")],
        [InlineKeyboardButton("🇬🇧 English", callback_data="change_lang_en")],
        [InlineKeyboardButton("🇹🇷 Татарча", callback_data="change_lang_tt")],
        [InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]
    ]
    await message.reply_text("🌐 Выберите язык:", reply_markup=InlineKeyboardMarkup(keyboard))


async def change_language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    return await set_language(update, context)

    db = Session()
    try:
        participant = db.query(Participant).filter_by(user_id=user_id).first()
        if participant:
            participant.language = lang
            db.commit()
    finally:
        db.close()

    is_admin = user_id in ADMIN_IDS
    await query.message.reply_text(
        lang_manager.get_text('language_changed', lang),
        reply_markup=get_main_keyboard(is_admin, lang)
    )
    try:
        await query.message.delete()
    except:
        pass


async def back_to_main(update: Update, context: ContextTypes.DEFAULT_TYPE):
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


async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        query = update.callback_query
        await query.answer()
        message = query.message
    else:
        message = update.message

    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await message.reply_text("❌ Нет доступа")
        return

    await message.reply_text(
        "⚙️ <b>Админ панель</b>\n\nВыберите действие:",
        parse_mode=ParseMode.HTML,
        reply_markup=get_admin_keyboard(get_user_lang(user_id))
    )


async def admin_back(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await admin_panel(update, context)


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    lang = get_user_lang(user_id)
    context.user_data.clear()
    await update.message.reply_text(
        lang_manager.get_text('button_cancel', lang),
        reply_markup=get_start_keyboard(lang)
    )
    return ConversationHandler.END


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.error(msg="Exception:", exc_info=context.error)


def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_error_handler(error_handler)

    # ========== 1. ВЫБОР ЯЗЫКА И РЕГИСТРАЦИЯ ==========
    # Выбор языка
    lang_conv = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={LANG: [CallbackQueryHandler(choose_lang, pattern='^(ru|en|tt)$')]},
        fallbacks=[CommandHandler('cancel', cancel)]
    )
    app.add_handler(lang_conv)

    # Регистрация
    reg_conv = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex('^📝 Зарегистрироваться$'), start_registration)],
        states={
            FULL_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            BIRTH_DATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_birth)],
            PHONE: [
                MessageHandler(filters.CONTACT, get_phone),
                MessageHandler(filters.TEXT & ~filters.COMMAND, get_phone)
            ],
            EMAIL: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_email)],
            CITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_city)],
            WORK_PLACE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_work_place)],
            EXPERIENCE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_experience)],
            PURPOSE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_purpose)],
            EXPECTATION: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_expectations)],
            SOURCE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_source)],
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )
    app.add_handler(reg_conv)

    # ========== 2. КОМАНДА /admin ==========
    app.add_handler(CommandHandler("admin", admin_command))

    # ========== 3. ОБРАБОТЧИКИ ГЛАВНОГО МЕНЮ (ДЛЯ ОДОБРЕННЫХ) ==========
    # Эти обработчики должны быть ПЕРВЫМИ среди MessageHandler'ов
    app.add_handler(MessageHandler(filters.Regex('^📋 Моя анкета$'), my_profile))
    app.add_handler(MessageHandler(filters.Regex('^📋 Задания$'), user_tasks_menu))
    #app.add_handler(MessageHandler(filters.Regex('^🌐 Язык$'), languages_menu))
    app.add_handler(MessageHandler(filters.Regex('^📢 Рассылки$'), broadcasts_menu))
    app.add_handler(MessageHandler(filters.Regex('^⚙️ Админ панель$'), admin_panel))

    # ========== 4. ОБРАБОТЧИК НАЧАЛЬНОГО МЕНЮ (ДО РЕГИСТРАЦИИ) ==========
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_start_menu))

    # ========== 5. ОБЩИЙ ОБРАБОТЧИК (НА СЛУЧАЙ, ЕСЛИ НИЧЕГО НЕ ПОДОШЛО) ==========
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # ========== 6. CALLBACK ОБРАБОТЧИКИ ==========
    app.add_handler(CallbackQueryHandler(change_language, pattern='^change_lang_'))
    app.add_handler(CallbackQueryHandler(back_to_main, pattern='^back_to_main$'))

    # Админ панель
    app.add_handler(CallbackQueryHandler(admin_panel, pattern='^admin_panel$'))
    app.add_handler(CallbackQueryHandler(admin_participants_list, pattern='^admin_participants$'))
    app.add_handler(CallbackQueryHandler(admin_activity, pattern='^admin_activity$'))
    app.add_handler(CallbackQueryHandler(admin_stats, pattern='^admin_stats$'))
    app.add_handler(CallbackQueryHandler(export_to_excel, pattern='^admin_export$'))
    app.add_handler(CallbackQueryHandler(admin_back, pattern='^admin_back$'))

    # Управление ботом
    app.add_handler(CallbackQueryHandler(bot_control_menu, pattern='^admin_bot_control$'))
    app.add_handler(CallbackQueryHandler(admin_restart_confirm, pattern='^admin_restart$'))
    app.add_handler(CallbackQueryHandler(admin_restart_execute, pattern='^admin_restart_execute$'))
    app.add_handler(CallbackQueryHandler(admin_logs, pattern='^admin_logs$'))
    app.add_handler(CallbackQueryHandler(admin_logs_download, pattern='^admin_logs_download$'))

    # Удаление участников
    app.add_handler(CallbackQueryHandler(admin_delete_menu, pattern='^admin_delete_menu$'))
    app.add_handler(CallbackQueryHandler(admin_delete_select, pattern='^admin_delete_select$'))
    app.add_handler(CallbackQueryHandler(admin_delete_select_confirm, pattern='^admin_delete_select_'))

    delete_conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(admin_delete_by_id, pattern='^admin_delete_by_id$')],
        states={
            DELETE_WAIT_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_delete_by_id_process)],
            DELETE_CONFIRM: [CallbackQueryHandler(admin_delete_confirm, pattern='^admin_delete_confirm$')]
        },
        fallbacks=[CallbackQueryHandler(admin_delete_cancel, pattern='^admin_delete_cancel$'),
                   CommandHandler('cancel', cancel)]
    )
    app.add_handler(delete_conv_handler)

    # Задания
    app.add_handler(CallbackQueryHandler(tasks_admin_menu, pattern='^tasks_admin_menu$'))
    app.add_handler(CallbackQueryHandler(task_list, pattern='^task_list$'))
    app.add_handler(CallbackQueryHandler(task_view, pattern='^task_view_'))

    task_create_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(task_create_start, pattern='^task_create$')],
        states={
            TASK_TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, task_create_title)],
            TASK_DESC: [MessageHandler(filters.TEXT & ~filters.COMMAND, task_create_desc)],
            TASK_POINTS: [MessageHandler(filters.TEXT & ~filters.COMMAND, task_create_points)],
            TASK_DEADLINE: [MessageHandler(filters.TEXT & ~filters.COMMAND, task_create_deadline)],
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )
    app.add_handler(task_create_handler)

    app.add_handler(CallbackQueryHandler(review_submissions, pattern='^task_review$'))
    app.add_handler(CallbackQueryHandler(review_task_select, pattern='^review_task_'))
    app.add_handler(CallbackQueryHandler(review_submission, pattern='^review_sub_'))
    app.add_handler(CallbackQueryHandler(download_file, pattern='^d_'))
    app.add_handler(CallbackQueryHandler(review_accept, pattern='^a_'))
    app.add_handler(CallbackQueryHandler(review_reject, pattern='^r_'))
    app.add_handler(CallbackQueryHandler(task_stats, pattern='^task_stats$'))

    user_task_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(user_task_start, pattern='^user_task_')],
        states={TASK_ANSWER: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, user_task_submit),
            MessageHandler(filters.PHOTO, user_task_submit),
            MessageHandler(filters.Document.ALL, user_task_submit)
        ]},
        fallbacks=[CommandHandler('cancel', cancel)]
    )
    app.add_handler(user_task_handler)

    # Модерация
    app.add_handler(CallbackQueryHandler(moderation_menu, pattern='^moderation_menu$'))
    app.add_handler(CallbackQueryHandler(mod_pending_list, pattern='^mod_pending$'))
    app.add_handler(CallbackQueryHandler(mod_approve, pattern='^mod_approve_'))
    app.add_handler(CallbackQueryHandler(mod_reject, pattern='^mod_reject_'))
    app.add_handler(CallbackQueryHandler(mod_approved_list, pattern='^mod_approved$'))
    app.add_handler(CallbackQueryHandler(mod_rejected_list, pattern='^mod_rejected$'))

    # Команда отмены
    app.add_handler(CommandHandler('cancel', cancel))

    logger.info("🚀 Бот запущен...")
    app.run_polling()


if __name__ == '__main__':
    main()