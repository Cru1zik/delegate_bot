from database import Session
print("Проверка импортов...")

try:
    from telegram import Update
    from telegram.constants import ParseMode
    print("✅ telegram импорты OK")
except Exception as e:
    print(f"❌ telegram импорты: {e}")

try:
    from config import BOT_TOKEN, ADMIN_IDS
    print("✅ config импорты OK")
    print(f"   ADMIN_IDS: {ADMIN_IDS}")
except Exception as e:
    print(f"❌ config импорты: {e}")

try:
    from database import Session, Participant, Activity
    print("✅ database импорты OK")
except Exception as e:
    print(f"❌ database импорты: {e}")

try:
    from keyboards import get_main_keyboard, get_cancel_keyboard
    print("✅ keyboards импорты OK")
except Exception as e:
    print(f"❌ keyboards импорты: {e}")

print("\nПроверка версий библиотек:")
import telegram
import sqlalchemy
import openpyxl

print(f"python-telegram-bot: {telegram.__version__}")
print(f"SQLAlchemy: {sqlalchemy.__version__}")
print(f"openpyxl: {openpyxl.__version__}")