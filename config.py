import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
