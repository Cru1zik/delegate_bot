import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


async def broadcasts_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        query = update.callback_query
        await query.answer()
        message = query.message
    else:
        message = update.message

    text = "📢 Рассылки\n\n🚧 РАЗДЕЛ В РАЗРАБОТКЕ 🚧"
    keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]]
    await message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))