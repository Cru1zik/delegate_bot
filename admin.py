import logging
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from database import Session, Participant, Activity
from config import ADMIN_IDS
from constants import DELETE_WAIT_ID, DELETE_CONFIRM
from keyboards import get_admin_keyboard

logger = logging.getLogger(__name__)


async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Админ панель"""
    # Проверяем, откуда пришел вызов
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
        reply_markup=get_admin_keyboard()
    )

async def admin_participants_list(update: Update, context:ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await query.edit_message_text("Нет доступа")
        return

    db = Session()
    try:
        participants = db.query(Participant).order_by(Participant.registered_at.desc()).all()

        if not participants:
            await query.edit_message_text(
                "Список участников пуст",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("Назад", callback_data='admin_panel')
                ]])
            )
            return

        text = "Список участников\n\n"

        for p in participants[:10]:
            reg_date = p.registered_at.strftime('%d.%m.%Y')
            last_act = p.last_activity.strftime('%d.%m.%Y %H:%M') if p.last_activity else "нет"

            text += (
                f"{p.full_name}\n"
                f"{p.email}\n"
                f"{p.phone}\n"
                f"Регистрация: {reg_date}\n"
                f"Активность: {last_act}\n"
                f"ID: {p.user_id}\n"
                f"{'─' * 20}\n"
            )

        if len(participants) > 10:
            text += f'\n... и ещё {len(participants) - 10} участников'

        keyboard = [
            [InlineKeyboardButton('Экспорт в Excel', callback_data='admin_export')],
            [InlineKeyboardButton('Назад', callback_data='admin_panel')]
        ]

        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    finally:
        db.close()


async def admin_activity(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отслеживание активности участников"""
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await query.edit_message_text("❌ Нет доступа")
        return

    db = Session()
    try:
        now = datetime.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_ago = now - timedelta(days=7)

        total = db.query(Participant).count()
        registered_today = db.query(Participant).filter(
            Participant.registered_at >= today_start
        ).count()
        registered_week = db.query(Participant).filter(
            Participant.registered_at >= week_ago
        ).count()

        # Активность за сегодня (последняя активность >= сегодня)
        active_today = db.query(Participant).filter(
            Participant.last_activity >= today_start
        ).count()

        # Последние 10 активных участников
        recent_activity = db.query(Participant).order_by(
            Participant.last_activity.desc()
        ).limit(10).all()

        text = (
            "📊 Активность участников\n\n"
            f"👥 Всего участников: {total}\n"
            f"📅 Зарегистрировано сегодня: {registered_today}\n"
            f"📆 За неделю: {registered_week}\n"
            f"⚡ Активны сегодня: {active_today}\n\n"
            "Последние активные участники:\n"
        )

        for p in recent_activity:
            time_ago = (now - p.last_activity).seconds // 60
            if time_ago < 60:
                time_str = f"{time_ago} мин назад"
            elif time_ago < 1440:
                time_str = f"{time_ago // 60} час назад"
            else:
                time_str = f"{(now - p.last_activity).days} дн назад"

            text += f"• {p.full_name}: {time_str}\n"

        keyboard = [
            [InlineKeyboardButton("🔄 Обновить", callback_data="admin_activity")],
            [InlineKeyboardButton("🔙 Назад", callback_data="admin_panel")]
        ]

        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    finally:
        db.close()

async def admin_stats(update: Update, context:ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await query.edit_message_text("Нет доступа")
        return

    db = Session()
    try:
        participants = db.query(Participant).all()

        purposes = {}
        for p in participants:
            purpose = p.purpose or 'other'
            purposes[purpose] = purposes.get(purpose, 0) + 1

        purpose_names = {
            'networking': 'Нетворкинг',
            'companies': 'Знакомство с компаниями',
            'job_search': 'Поиск работы',
            'practice': 'Практика от экспертов',
            'orientation': 'Профориентация',
            'discussion': 'Обсуждение вопросов',
            'other': 'Другое'
        }

        text = "Статистика по целям\n\n"
        for key, name in purpose_names.items():
            count = purposes.get(key, 0)
            percentage = (count / len(participants) * 100) if participants else 0
            text += f"{name}: {count} ({percentage:.1f}%)\n"

        sources = {}
        for p in participants:
            source = p.source or 'other'
            sources[source] = sources.get(source, 0) + 1

        source_names = {
            'aiesec': 'AIESEC',
            'friend': 'Друг',
            'tg_channel': 'ТГ-канал',
            'vk_group': 'ВК группа',
            'publication': 'Публикация',
            'university': 'Университет',
            'ambassador': 'Амбассадор',
            'other': 'Другое'
        }

        text += "\n Источники информации\n"
        for key, name in source_names.items():
            count = sources.get(key, 0)
            text += f'{name}: {count}\n'

        keyboard = [
            [InlineKeyboardButton("Обновить", callback_data="admin_stats")],
            [InlineKeyboardButton("Назад", callback_data="admin_panel")]
        ]

        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    finally:
        db.close()

async def admin_back(update: Update, context:ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await admin_panel(update, context)


async def admin_delete_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await query.edit_message_text("❌ Нет доступа")
        return
    keyboard = [
        [InlineKeyboardButton("🔍 Удалить по ID", callback_data="admin_delete_by_id")],
        [InlineKeyboardButton("👥 Выбрать из списка", callback_data="admin_delete_select")],
        [InlineKeyboardButton("🔙 Назад", callback_data="admin_panel")]
    ]
    await query.edit_message_text(
        "🗑️ Удаление участника\n\nВыберите способ:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def admin_delete_by_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("🗑️ Введите Telegram ID участника для удаления:")
    return DELETE_WAIT_ID


async def admin_delete_by_id_process(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        target_id = int(update.message.text)
    except ValueError:
        await update.message.reply_text("❌ Неверный формат ID")
        return DELETE_WAIT_ID

    db = Session()
    try:
        participant = db.query(Participant).filter_by(user_id=target_id).first()
        if not participant:
            await update.message.reply_text(f"❌ Участник с ID {target_id} не найден")
            return DELETE_WAIT_ID
        context.user_data['delete_target_id'] = target_id
        keyboard = [
            [InlineKeyboardButton("✅ Да, удалить", callback_data="admin_delete_confirm"),
             InlineKeyboardButton("❌ Нет, отмена", callback_data="admin_delete_cancel")]
        ]
        await update.message.reply_text(
            f"🗑️ Удалить {participant.full_name} (ID: {target_id})?",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return DELETE_CONFIRM
    finally:
        db.close()


async def admin_delete_select(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    db = Session()
    try:
        participants = db.query(Participant).order_by(Participant.registered_at.desc()).limit(20).all()
        if not participants:
            await query.edit_message_text("❌ Нет участников")
            return
        keyboard = []
        for p in participants:
            keyboard.append([InlineKeyboardButton(f"{p.full_name} (ID: {p.user_id})", callback_data=f"admin_delete_select_{p.user_id}")])
        keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="admin_delete_menu")])
        await query.edit_message_text("Выберите участника:", reply_markup=InlineKeyboardMarkup(keyboard))
    finally:
        db.close()


async def admin_delete_select_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    target_id = int(query.data.split('_')[3])
    context.user_data['delete_target_id'] = target_id
    db = Session()
    try:
        participant = db.query(Participant).filter_by(user_id=target_id).first()
        if not participant:
            await query.edit_message_text("❌ Участник не найден")
            return
        keyboard = [
            [InlineKeyboardButton("✅ Да, удалить", callback_data="admin_delete_confirm"),
             InlineKeyboardButton("❌ Нет, отмена", callback_data="admin_delete_cancel")]
        ]
        await query.edit_message_text(
            f"🗑️ Удалить {participant.full_name} (ID: {target_id})?",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    finally:
        db.close()



async def admin_delete_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    target_id = context.user_data.get('delete_target_id')
    if not target_id:
        await query.edit_message_text("❌ Ошибка")
        return
    db = Session()
    try:
        participant = db.query(Participant).filter_by(user_id=target_id).first()
        if participant:
            name = participant.full_name
            db.delete(participant)
            db.commit()
            await query.edit_message_text(f"✅ Участник {name} удален")
        else:
            await query.edit_message_text("❌ Участник не найден")
    finally:
        db.close()
        context.user_data.clear()

async def admin_delete_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data.clear()
    await query.edit_message_text("❌ Удаление отменено")



