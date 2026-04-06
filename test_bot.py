# test_bot.py
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram.constants import ParseMode
from config import BOT_TOKEN

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    logger.info(f"Start вызван пользователем {user.id}")

    try:
        await update.message.reply_text(
            f"Привет, {user.first_name}! 👋\n"
            f"Это тестовая версия бота.",
            reply_markup=None
        )
        logger.info("Сообщение отправлено успешно")
    except Exception as e:
        logger.error(f"Ошибка: {e}", exc_info=True)


def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))

    logger.info("Тестовый бот запущен")
    app.run_polling()


if __name__ == "__main__":
    main()