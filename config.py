import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
ADMIN_IDS = [int(id) for id in os.getenv('ADMIN_IDS', '').split(',') if id]
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///participants.db')
TIMEZONE = 'Europe/Moscow'

print('Загруженные настройки:')
print(f'ADMIN_ADS:{ADMIN_IDS}')
print(f'DATABASE_URL:{DATABASE_URL}')
