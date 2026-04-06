import os
import sys
import asyncio
import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from config import ADMIN_IDS

logger = logging.getLogger(__name__)


async def bot_control_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await query.edit_message_text("❌ Нет доступа")
        return
    keyboard = [
        [InlineKeyboardButton("🔄 Перезапуск бота", callback_data="admin_restart")],
        [InlineKeyboardButton("📋 Последние логи", callback_data="admin_logs")],
        [InlineKeyboardButton("🔙 Назад", callback_data="admin_panel")]
    ]
    await query.edit_message_text(
        "🤖 Управление ботом\n\nВыберите действие:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def admin_restart_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "⚠️ Подтверждение перезапуска\n\n"
        "Вы действительно хотите перезапустить бота?\n\n"
        "• Бот будет недоступен 3-5 секунд\n"
        "• Все текущие операции прервутся",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ Да, перезапустить", callback_data="admin_restart_execute")],
            [InlineKeyboardButton("❌ Отмена", callback_data="admin_bot_control")]
        ])
    )


async def admin_restart_execute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("🔄 Перезапуск...\n\nБот будет перезапущен через 3 секунды.")
    await asyncio.sleep(3)
    python = sys.executable
    os.execl(python, python, *sys.argv)


async def admin_logs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    log_dir = "logs"
    if not os.path.exists(log_dir):
        await query.edit_message_text("📋 Лог-файлы не найдены")
        return
    log_files = [f for f in os.listdir(log_dir) if f.endswith('.log')]
    if not log_files:
        await query.edit_message_text("📋 Лог-файлы не найдены")
        return
    log_files.sort(reverse=True)
    latest_log = os.path.join(log_dir, log_files[0])
    try:
        with open(latest_log, 'r', encoding='utf-8') as f:
            lines = f.readlines()[-30:]
            logs = ''.join(lines)
        await query.edit_message_text(f"📋 Последние строки лога:\n\n<code>{logs}</code>", parse_mode='HTML')
    except Exception as e:
        await query.edit_message_text(f"❌ Ошибка: {e}")


async def admin_logs_download(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    log_dir = "logs"
    if not os.path.exists(log_dir):
        await query.edit_message_text("📋 Лог-файлы не найдены")
        return
    log_files = [f for f in os.listdir(log_dir) if f.endswith('.log')]
    if not log_files:
        await query.edit_message_text("📋 Лог-файлы не найдены")
        return
    log_files.sort(reverse=True)
    latest_log = os.path.join(log_dir, log_files[0])
    try:
        with open(latest_log, 'rb') as f:
            await context.bot.send_document(
                chat_id=update.effective_user.id,
                document=f,
                filename=log_files[0],
                caption=f"📋 Лог-файл от {datetime.now().strftime('%d.%m.%Y %H:%M')}"
            )
        await query.edit_message_text("✅ Лог-файл отправлен!")
    except Exception as e:
        await query.edit_message_text(f"❌ Ошибка: {e}")