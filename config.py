"""
Конфигурация приложения
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# ========== БОТ ==========
BOT_TOKEN = os.getenv('BOT_TOKEN')
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не установлен в .env файле")

ADMIN_IDS = [int(id.strip()) for id in os.getenv('ADMIN_IDS', '').split(',') if id.strip()]

# ========== ПУТИ ==========
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / 'data'
USER_DATA_DIR = DATA_DIR / 'user_data'
EXAMPLES_DIR = DATA_DIR / 'examples'
LOGS_DIR = BASE_DIR / 'logs'

# Создаём необходимые директории
for directory in [DATA_DIR, USER_DATA_DIR, EXAMPLES_DIR, LOGS_DIR]:
    directory.mkdir(exist_ok=True)

# ========== ФАЙЛЫ ==========
MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE_MB', 10)) * 1024 * 1024  # в байтах
ALLOWED_EXTENSIONS = set(os.getenv('ALLOWED_EXTENSIONS', 'csv,xlsx,xls').split(','))

# ========== БАЗА ДАННЫХ ==========
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///data/analytics.db')

# ========== ЛОГИРОВАНИЕ ==========
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = os.getenv('LOG_FILE', 'logs/bot.log')

print(f"✅ Конфигурация загружена. Бот готов!")
