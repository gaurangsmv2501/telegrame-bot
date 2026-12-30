import os
from dotenv import load_dotenv
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
DATABASE_URL = os.getenv("DATABASE_URL", "")
BOT_NAME = os.getenv("BOT_NAME", "Education Quiz Pro")
ADMIN_IDS = {int(x.strip()) for x in os.getenv("ADMIN_TELEGRAM_IDS", "").split(",") if x.strip().isdigit()}
if not BOT_TOKEN or not DATABASE_URL or not ADMIN_IDS:
    raise RuntimeError("Set BOT_TOKEN, DATABASE_URL and ADMIN_TELEGRAM_IDS in .env")
