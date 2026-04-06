import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from database import Session, Participant
from config import ADMIN_IDS
from keyboards import get_main_keyboard

logger = logging.getLogger(__name__)

STATUS_PENDING = 'pending'
STATUS_APPROVED = 'approved'
STATUS_REJECTED = 'rejected'


async def moderation_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await query.edit_message_text("❌ Нет доступа")
        return

    db = Session()
    try:
        pending_count = db.query(Participant).filter_by(status=STATUS_PENDING).count()
        approved_count = db.query(Participant).filter_by(status=STATUS_APPROVED).count()
        rejected_count = db.query(Participant).filter_by(status=STATUS_REJECTED).count()

        text = (
            f"👥 Модерация участников\n\n"
            f"⏳ Ожидают рассмотрения: {pending_count}\n"
            f"✅ Одобрено: {approved_count}\n"
            f"❌ Отклонено: {rejected_count}\n\n"
            f"Выберите действие:"
        )

        keyboard = [
            [InlineKeyboardButton(f"📋 Заявки на рассмотрение ({pending_count})", callback_data="mod_pending")],
            [InlineKeyboardButton("✅ Одобренные", callback_data="mod_approved")],
            [InlineKeyboardButton("❌ Отклоненные", callback_data="mod_rejected")],
            [InlineKeyboardButton("🔙 Назад", callback_data="admin_panel")]
        ]

        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
    finally:
        db.close()


async def mod_pending_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await query.edit_message_text("❌ Нет доступа")
        return

    db = Session()
    try:
        participants = db.query(Participant).filter_by(status=STATUS_PENDING).order_by(
            Participant.registered_at.desc()).all()
        if not participants:
            await query.edit_message_text(
                "✅ Нет заявок на рассмотрение",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Назад", callback_data="moderation_menu")]])
            )
            return

        text = "📋 Заявки на рассмотрение:\n\n"
        keyboard = []
        for p in participants:
            text += f"👤 <b>{p.full_name}</b>\n📧 {p.email}\n📱 {p.phone}\n🏙 {p.city}\n🏢 {p.work_place}\n🎯 Цель: {p.purpose}\n📅 {p.registered_at.strftime('%d.%m.%Y %H:%M')}\n\n"
            keyboard.append([
                InlineKeyboardButton(f"✅ Одобрить {p.full_name}", callback_data=f"mod_approve_{p.id}"),
                InlineKeyboardButton(f"❌ Отклонить {p.full_name}", callback_data=f"mod_reject_{p.id}")
            ])
        keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="moderation_menu")])
        await query.edit_message_text(text, parse_mode='HTML', reply_markup=InlineKeyboardMarkup(keyboard))
    finally:
        db.close()


async def mod_approve(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Одобрить участника"""
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await query.edit_message_text("❌ Нет доступа")
        return

    participant_id = int(query.data.split('_')[2])
    db = Session()
    try:
        participant = db.query(Participant).filter_by(id=participant_id).first()
        if not participant:
            await query.edit_message_text("❌ Участник не найден")
            return

        participant.status = 'approved'
        participant.reviewed_at = datetime.now()
        participant.reviewed_by = user_id
        db.commit()

        lang = participant.language or 'ru'

        try:
            # Отправляем поздравление
            await context.bot.send_message(
                participant.user_id,
                "🎉 <b>Поздравляем! Вы прошли на форум!</b>\n\n"
                "Ваша заявка одобрена. Теперь вам доступны все функции бота.",
                parse_mode='HTML'
            )
            # Отправляем главное меню
            await context.bot.send_message(
                participant.user_id,
                "Главное меню:",
                reply_markup=get_main_keyboard(False, lang)  # Полное меню
            )
        except Exception as e:
            logger.error(f"Не удалось уведомить участника: {e}")

        await query.edit_message_text(
            f"✅ Участник <b>{participant.full_name}</b> одобрен!",
            parse_mode='HTML',
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 К заявкам", callback_data="mod_pending")]])
        )
    finally:
        db.close()


async def mod_reject(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await query.edit_message_text("❌ Нет доступа")
        return

    participant_id = int(query.data.split('_')[2])
    db = Session()
    try:
        participant = db.query(Participant).filter_by(id=participant_id).first()
        if not participant:
            await query.edit_message_text("❌ Участник не найден")
            return

        participant.status = STATUS_REJECTED
        participant.reviewed_at = datetime.now()
        participant.reviewed_by = user_id
        db.commit()

        try:
            await context.bot.send_message(
                participant.user_id,
                "🙏 <b>Спасибо за интерес к нашему форуму!</b>\n\n"
                "К сожалению, в этот раз мы не можем пригласить вас на мероприятие.\n\n"
                "Но мы будем рады видеть вас на наших следующих мероприятиях!",
                parse_mode='HTML'
            )
        except Exception as e:
            logger.error(f"Не удалось уведомить участника: {e}")

        await query.edit_message_text(
            f"❌ Участник <b>{participant.full_name}</b> отклонен.",
            parse_mode='HTML',
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 К заявкам", callback_data="mod_pending")]])
        )
    finally:
        db.close()


async def mod_approved_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await query.edit_message_text("❌ Нет доступа")
        return

    db = Session()
    try:
        participants = db.query(Participant).filter_by(status=STATUS_APPROVED).order_by(
            Participant.registered_at.desc()).all()
        if not participants:
            await query.edit_message_text(
                "✅ Нет одобренных участников",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Назад", callback_data="moderation_menu")]])
            )
            return

        text = "✅ <b>Одобренные участники:</b>\n\n"
        for p in participants:
            text += f"👤 <b>{p.full_name}</b>\n📧 {p.email}\n📱 {p.phone}\n🏙 {p.city}\n📅 Регистрация: {p.registered_at.strftime('%d.%m.%Y %H:%M')}\n"
            if p.reviewed_at:
                text += f"✅ Одобрен: {p.reviewed_at.strftime('%d.%m.%Y %H:%M')}\n"
            text += "-" * 30 + "\n\n"

        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="moderation_menu")]]
        await query.edit_message_text(text, parse_mode='HTML', reply_markup=InlineKeyboardMarkup(keyboard))
    finally:
        db.close()


async def mod_rejected_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await query.edit_message_text("❌ Нет доступа")
        return

    db = Session()
    try:
        participants = db.query(Participant).filter_by(status=STATUS_REJECTED).order_by(
            Participant.registered_at.desc()).all()
        if not participants:
            await query.edit_message_text(
                "❌ Нет отклоненных участников",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Назад", callback_data="moderation_menu")]])
            )
            return

        text = "❌ <b>Отклоненные участники:</b>\n\n"
        for p in participants:
            text += f"👤 <b>{p.full_name}</b>\n📧 {p.email}\n📱 {p.phone}\n🏙 {p.city}\n📅 Регистрация: {p.registered_at.strftime('%d.%m.%Y %H:%M')}\n"
            if p.reviewed_at:
                text += f"❌ Отклонен: {p.reviewed_at.strftime('%d.%m.%Y %H:%M')}\n"
            text += "-" * 30 + "\n\n"

        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="moderation_menu")]]
        await query.edit_message_text(text, parse_mode='HTML', reply_markup=InlineKeyboardMarkup(keyboard))
    finally:
        db.close()