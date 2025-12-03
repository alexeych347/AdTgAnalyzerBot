"""
ПРОСТОЙ И НАДЁЖНЫЙ main.py
Использует только то, что точно есть в handlers.py
"""
import logging
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackQueryHandler
from telegram import Update
import config
from bot import handlers

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def main():
    """Запуск бота"""
    try:
        print("=" * 50)
        print("🤖 AdData Analyzer Bot")
        print("=" * 50)
        print("Запускается надёжная версия...")
        
        # Создаём приложение
        app = Application.builder().token(config.BOT_TOKEN).build()
        
        # ========== ОСНОВНЫЕ ОБРАБОТЧИКИ ==========
        print("🔧 Добавляю обработчики...")
        
        # Команды
        app.add_handler(CommandHandler("start", handlers.start_command))
        print("  ✅ /start")
        
        app.add_handler(CommandHandler("help", handlers.help_command))
        print("  ✅ /help")
        
        app.add_handler(CommandHandler("upload", handlers.upload_command))
        print("  ✅ /upload")
        
        app.add_handler(CommandHandler("analyze", handlers.analyze_command))
        print("  ✅ /analyze")
        
        app.add_handler(CommandHandler("example", handlers.example_command))
        print("  ✅ /example")
        
        app.add_handler(CommandHandler("cancel", handlers.cancel_command))
        print("  ✅ /cancel")
        
        # Файлы
        app.add_handler(MessageHandler(filters.Document.ALL, handlers.handle_document))
        print("  ✅ Обработка файлов")
        
        # Инлайн-кнопки
        app.add_handler(CallbackQueryHandler(handlers.button_callback))
        print("  ✅ Инлайн-кнопки")
        
        # Текст
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handlers.handle_text_message))
        print("  ✅ Текстовые сообщения")
        
        # Ошибки
        app.add_error_handler(handlers.error_handler)
        print("  ✅ Обработчик ошибок")
        
        print("=" * 50)
        print("🚀 Бот запущен!")
        print("Для остановки: Ctrl+C")
        print("=" * 50)
        
        # Запускаем
        app.run_polling(allowed_updates=Update.ALL_TYPES)
        
    except KeyboardInterrupt:
        print("\n🛑 Бот остановлен")
    except Exception as e:
        logger.error(f"Ошибка запуска: {e}")
        print(f"\n❌ Критическая ошибка: {e}")

if __name__ == "__main__":
    main()
