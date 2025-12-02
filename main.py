import logging
from telegram.ext import Application
import config

logging.basicConfig(level=logging.INFO)

async def main():
    app = Application.builder().token(config.BOT_TOKEN).build()
    print("Бот запущен...")
    await app.run_polling()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
