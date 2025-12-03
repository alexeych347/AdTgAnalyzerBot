"""
handlers.py СО СТИКЕРАМИ
Все функции работают + добавлены стикеры
"""
import logging
import asyncio
from datetime import datetime
from pathlib import Path
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
import pandas as pd
import config

# Импорты из core
try:
    from core.analyzer import DataAnalyzer
    from core.visualizer import DataVisualizer
    HAS_CORE_MODULES = True
except ImportError as e:
    logging.warning(f"Не удалось импортировать core модули: {e}")
    HAS_CORE_MODULES = False

logger = logging.getLogger(__name__)

# ========== СТИКЕРЫ ==========

STICKERS = {
    "processing": "CAACAgIAAxkBAAIBE2ZfLiCf-Jc-30am4OnkCjJ_46rUAALEAQAC0l7wSrxA7Cl1il5LNAQ",
    "success": "CAACAgIAAxkBAAIBFWZfLjggVfHivDyK-cAToQkCwMDhAAK-AQAC0l7wSq9ej1Bcn3InNAQ",
    "error": "CAACAgIAAxkBAAIBF2ZfLlRQSMXc_7OT9fOQXgABKCPMXwACvwEAAtJe8Eo0oM2u73Z9JjQE",
    "hello": "CAACAgIAAxkBAAIBHmZfLwqB1-nx5vwkdLQx9A7fWv7JAAK6AQAC0l7wSh2Cgq5rVpSPNAQ",
    "info": "CAACAgIAAxkBAAIBGWZfLmXHf6lTX-7qXAl6sUu7G5dWAAK_AQAC0l7wSvOtyq8sFQYcNAQ",
    "analyze": "CAACAgIAAxkBAAIBH2ZfLxMT5ttoPJTFRnIjX1D_HYJtAAK7AQAC0l7wSgLpV_P9KXHPNAQ",
    "trends": "CAACAgIAAxkBAAIBIGZfLyy80pV7P4D81sQzOIQ1ps7hAAK8AQAC0l7wSt_PKj6NHK8FNAQ",
    "celebration": "CAACAgIAAxkBAAIBIWZfLzZ9OczwNXr6vOASO5TDTi0QAAK9AQAC0l7wSlTl23eNXrOLNAQ",
    "waiting": "CAACAgIAAxkBAAIBEWZfLhTRB1CgxG_v_b6QvJfTKlG_AALFAQAC0l7wSuiJGgqO_WdJNAQ"
}

async def send_sticker_func(message, sticker_type="success"):
    """Отправка стикера по типу"""
    try:
        if sticker_type in STICKERS:
            await message.reply_sticker(STICKERS[sticker_type])
    except Exception as e:
        logger.warning(f"Не удалось отправить стикер {sticker_type}: {e}")

# ========== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ==========

def format_number(num):
    """Форматирование чисел"""
    try:
        return f"{num:,.0f}".replace(",", " ")
    except:
        return str(num)

async def send_reply(update: Update, text: str, parse_mode='Markdown', reply_markup=None):
    """Безопасная отправка сообщения"""
    try:
        if update.callback_query:
            await update.callback_query.message.reply_text(text, parse_mode=parse_mode, reply_markup=reply_markup)
        elif update.message:
            await update.message.reply_text(text, parse_mode=parse_mode, reply_markup=reply_markup)
    except Exception as e:
        logger.error(f"Ошибка отправки: {e}")

# ========== КОМАНДЫ ==========

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start - ГЛАВНОЕ МЕНЮ С КНОПКАМИ"""
    try:
        user = update.effective_user
        logger.info(f"Пользователь {user.id} вызвал /start")
        
        keyboard = [
            [InlineKeyboardButton(" Загрузить файл", callback_data="upload_file")],
            [InlineKeyboardButton(" Пример данных", callback_data="show_example")],
            [InlineKeyboardButton(" Анализ ROI", callback_data="analyze_roi")],
            [InlineKeyboardButton(" Анализ CPC", callback_data="analyze_cpc")],
            [InlineKeyboardButton(" Помощь", callback_data="show_help")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        text = f"""
 Привет, {user.first_name}!

 *AdData Analyzer*  анализ рекламных данных.

 *Что умеет:*
 Обработка CSV/Excel файлов
 Анализ ROI, CPC, CPA
 Статистика кампаний
 Быстрые отчёты
 Графики и визуализация

 *Начните с кнопки " Загрузить файл"*
        """
        
        await update.message.reply_text(text, parse_mode='Markdown', reply_markup=reply_markup)
        
    except Exception as e:
        logger.error(f"Ошибка start_command: {e}")
        await update.message.reply_text(" Ошибка! Попробуйте /start снова.")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /help"""
    text = """
 *Справка по боту*

 *Как использовать:*
1. Нажмите " Загрузить файл"
2. Отправьте CSV или Excel файл
3. Дождитесь обработки
4. Используйте кнопки анализа

 *Требования к файлу:*
 Форматы: CSV, Excel (.xlsx, .xls)
 Максимум: 10 МБ
 Обязательные колонки: campaign, spend, clicks

 *Доступный анализ:*
 ROI - если есть revenue
 CPC/CPA - базовая эффективность
 Статистика - общая информация
 Графики - визуализация данных

 *Команды:*
/start - главное меню
/help - эта справка
/upload - загрузить файл
/analyze - анализ данных
/example - пример файла
/cancel - отмена
    """
    await update.message.reply_text(text, parse_mode='Markdown')

async def upload_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /upload"""
    await update.message.reply_text(
        " *Загрузите файл:*\n\n"
        "Просто отправьте CSV или Excel файл в этот чат!\n"
        "Я автоматически его обработаю и покажу кнопки анализа.",
        parse_mode='Markdown'
    )

async def analyze_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /analyze"""
    await update.message.reply_text(
        " *Анализ данных:*\n\n"
        "После загрузки файла используйте кнопки для анализа.\n"
        "Если кнопок нет, загрузите файл командой /upload",
        parse_mode='Markdown'
    )

async def example_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /example"""
    text = """
 *Пример файла для анализа:*

*CSV формат:*
campaign,date,spend,clicks,conversions,revenue
Google_Ads,2024-01-01,10000,5000,250,50000
Facebook_Ads,2024-01-01,8000,4000,200,40000
Instagram_Ads,2024-01-02,6000,3000,150,30000


*Обязательные колонки:*
 campaign - название кампании
 spend - затраты (число)
 clicks - клики (число)

*Опциональные колонки:*
 date - дата (ГГГГ-ММ-ДД)
 conversions - конверсии
 revenue - доход
    """
    await update.message.reply_text(text, parse_mode='Markdown')

async def cancel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /cancel"""
    if context.user_data:
        context.user_data.clear()
    await update.message.reply_text(" Операция отменена. Используйте /start")

# ========== АНАЛИЗ ТРЕНДОВ ==========

async def show_trends(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Анализ трендов по времени"""
    try:
        logger.info("Анализ трендов вызван")
        
        if update.callback_query:
            message = update.callback_query.message
        elif update.message:
            message = update.message
        else:
            return
        
        if 'data_analyzer' not in context.user_data:
            await message.reply_text(" Сначала загрузите файл!")
            return
        
        analyzer = context.user_data['data_analyzer']
        df = analyzer.df
        
        if 'date' not in df.columns:
            await message.reply_text(
                " Для анализа трендов нужен столбец 'date'.\n\n"
                " Добавьте колонку с датами в формате ГГГГ-ММ-ДД.",
                parse_mode='Markdown'
            )
            return
        
        try:
            df['date'] = pd.to_datetime(df['date'])
            daily_stats = df.groupby('date').agg({
                'spend': 'sum',
                'clicks': 'sum',
                'conversions': 'sum' if 'conversions' in df.columns else None,
                'revenue': 'sum' if 'revenue' in df.columns else None
            }).reset_index()
            
            daily_stats = daily_stats.sort_values('date')
            
            result = " *Анализ трендов по дням:*\n\n"
            
            for _, row in daily_stats.tail(5).iterrows():
                date_str = row['date'].strftime('%d.%m.%Y')
                result += f" *{date_str}*\n"
                result += f"    Затраты: {format_number(row['spend'])} руб\n"
                result += f"    Клики: {format_number(row['clicks'])}\n"
                
                if 'conversions' in daily_stats.columns and pd.notnull(row.get('conversions')):
                    result += f"    Конверсий: {format_number(row['conversions'])}\n"
                
                if 'revenue' in daily_stats.columns and pd.notnull(row.get('revenue')):
                    result += f"    Доход: {format_number(row['revenue'])} руб\n"
                
                result += "\n"
            
            if len(daily_stats) >= 2:
                last = daily_stats.iloc[-1]
                prev = daily_stats.iloc[-2]
                
                spend_change = ((last['spend'] - prev['spend']) / prev['spend'] * 100) if prev['spend'] > 0 else 0
                clicks_change = ((last['clicks'] - prev['clicks']) / prev['clicks'] * 100) if prev['clicks'] > 0 else 0
                
                result += f" *Изменения за день:*\n"
                result += f"    Затраты: {'' if spend_change > 0 else ''} {spend_change:+.1f}%\n"
                result += f"    Клики: {'' if clicks_change > 0 else ''} {clicks_change:+.1f}%\n"
            
            result += f"\n *Общая статистика:*\n"
            result += f"    Период: {daily_stats['date'].min().strftime('%d.%m.%Y')} - {daily_stats['date'].max().strftime('%d.%m.%Y')}\n"
            result += f"    Дней с данными: {len(daily_stats)}\n"
            result += f"    Средние затраты в день: {format_number(daily_stats['spend'].mean())} руб\n"
            
            await message.reply_text(result, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Ошибка анализа дат: {e}")
            await message.reply_text(
                " Ошибка анализа дат!\n"
                "Проверьте формат дат (должно быть ГГГГ-ММ-ДД)."
            )
        
    except Exception as e:
        logger.error(f"Ошибка анализа трендов: {e}")
        if update.callback_query:
            await update.callback_query.message.reply_text(" Ошибка при анализе трендов")

# ========== ОБРАБОТКА ФАЙЛОВ ==========

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка загруженных файлов"""
    try:
        user = update.effective_user
        document = update.message.document
        
        logger.info(f"Начало обработки файла: {document.file_name}")
        
        # Стикер "ожидание"
        await send_sticker_func(update.message, "waiting")
        await update.message.reply_text(f" *Получил файл:* {document.file_name}", parse_mode='Markdown')
        await update.message.reply_text(" *Загружаю...*", parse_mode='Markdown')
        
        file = await document.get_file()
        file_ext = document.file_name.split('.')[-1].lower()
        file_path = config.USER_DATA_DIR / f"{user.id}_{datetime.now().timestamp()}.{file_ext}"
        
        await file.download_to_drive(file_path)
        
        # Стикер "обработка"
        await send_sticker_func(update.message, "processing")
        await update.message.reply_text(" *Файл скачан. Анализирую...*", parse_mode='Markdown')
        
        try:
            if file_ext == 'csv':
                df = pd.read_csv(file_path, nrows=1000)
            else:
                df = pd.read_excel(file_path, nrows=1000)
            
            logger.info(f"Файл прочитан: {len(df)} строк")
            
            # Стикер "успех"
            await send_sticker_func(update.message, "success")
            
            result = f"""
 *ФАЙЛ ОБРАБОТАН!*

 *Статистика:*
 Строк: {len(df):,}
 Колонок: {len(df.columns)}
 Колонки: {', '.join(list(df.columns)[:5])}
            """
            
            if 'spend' in df.columns:
                total_spend = df['spend'].sum()
                result += f"\n *Затраты:* {format_number(total_spend)} руб"
            
            if 'clicks' in df.columns:
                total_clicks = df['clicks'].sum()
                result += f"\n *Клики:* {format_number(total_clicks)}"
            
            await update.message.reply_text(result, parse_mode='Markdown')
            
            # Сохраняем данные
            context.user_data['processed_data'] = df
            
            # Создаём анализатор
            if HAS_CORE_MODULES:
                try:
                    context.user_data['data_analyzer'] = DataAnalyzer(data_frame=df)
                except:
                    class SimpleAnalyzer:
                        def __init__(self, df):
                            self.df = df
                    context.user_data['data_analyzer'] = SimpleAnalyzer(df)
            else:
                class SimpleAnalyzer:
                    def __init__(self, df):
                        self.df = df
                context.user_data['data_analyzer'] = SimpleAnalyzer(df)
            
            # Кнопки для анализа
            keyboard = [
                [InlineKeyboardButton(" ROI анализ", callback_data="roi")],
                [InlineKeyboardButton(" CPC анализ", callback_data="cpc")],
                [InlineKeyboardButton(" Тренды", callback_data="trends")],
                [InlineKeyboardButton(" Статистика", callback_data="stats")],
                [InlineKeyboardButton(" Графики", callback_data="visualize")],
                [InlineKeyboardButton(" Новый файл", callback_data="new_file")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                " *Выберите тип анализа:*",
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
            
        except Exception as e:
            logger.error(f"Ошибка анализа файла: {e}")
            # Стикер "ошибка"
            await send_sticker_func(update.message, "error")
            await update.message.reply_text(f" *Ошибка:* {str(e)[:100]}", parse_mode='Markdown')
            
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        await send_sticker_func(update.message, "error")
        await update.message.reply_text(" *Критическая ошибка обработки файла.*", parse_mode='Markdown')

# ========== ОБРАБОТКА ИНЛАЙН-КНОПОК ==========

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка ВСЕХ инлайн-кнопок"""
    query = update.callback_query
    
    try:
        await query.answer()
        logger.info(f" Ответ на callback отправлен для: {query.data}")
    except Exception as e:
        logger.error(f"Ошибка answer: {e}")
    
    callback_data = query.data
    logger.info(f" Обрабатываю кнопку: {callback_data}")
    
    try:
        # ГЛАВНОЕ МЕНЮ
        if callback_data == "upload_file":
            logger.info(" Обработка: Загрузить файл")
            await send_sticker_func(query.message, "waiting")
            await query.message.reply_text(" *Отправьте мне CSV или Excel файл!*", parse_mode='Markdown')
        
        elif callback_data == "show_example":
            logger.info(" Обработка: Пример")
            await send_sticker_func(query.message, "info")
            await query.message.reply_text(
                " *Пример CSV файла:*\n\n"
                "```\n"
                "campaign,date,spend,clicks,conversions,revenue\n"
                "Google_Ads,2024-01-01,10000,5000,250,50000\n"
                "Facebook_Ads,2024-01-01,8000,4000,200,40000\n"
                "```",
                parse_mode='Markdown'
            )
        
        elif callback_data == "show_help":
            logger.info(" Обработка: Помощь")
            await send_sticker_func(query.message, "info")
            await query.message.reply_text(
                "ℹ *Помощь:*\n\n"
                "1. Нажмите ' Загрузить файл'\n"
                "2. Отправьте CSV/Excel\n"
                "3. Используйте кнопки анализа\n\n"
                "Или используйте команды:\n"
                "/start - главное меню\n"
                "/help - справка",
                parse_mode='Markdown'
            )
        
        # АНАЛИЗ ДАННЫХ
        elif callback_data == "analyze_roi":
            logger.info(" Обработка: ROI анализ")
            await send_sticker_func(query.message, "analyze")
            await query.message.reply_text(" *ROI анализ:*\n\nДля этого анализа нужен файл с колонкой 'revenue' (доход).", parse_mode='Markdown')
        
        elif callback_data == "analyze_cpc":
            logger.info(" Обработка: CPC анализ")
            await send_sticker_func(query.message, "analyze")
            await query.message.reply_text(" *CPC анализ:*\n\nДля этого анализа загрузите файл с данными.", parse_mode='Markdown')
        
        elif callback_data == "roi":
            logger.info(" Обработка: ROI (после файла)")
            try:
                if 'data_analyzer' not in context.user_data:
                    await query.message.reply_text(" Сначала загрузите файл!")
                    return
                
                analyzer = context.user_data['data_analyzer']
                df = analyzer.df
                
                if 'revenue' not in df.columns:
                    await query.message.reply_text(
                        " *Для ROI анализа нужна колонка 'revenue'*\n\n"
                        "Добавьте в файл колонку с доходом и загрузите заново.",
                        parse_mode='Markdown'
                    )
                    return
                
                spend = df['spend'].sum()
                revenue = df['revenue'].sum()
                roi = ((revenue - spend) / spend * 100) if spend > 0 else 0
                
                # Стикер в зависимости от ROI
                if roi > 100:
                    await send_sticker_func(query.message, "celebration")
                elif roi > 0:
                    await send_sticker_func(query.message, "success")
                else:
                    await send_sticker_func(query.message, "error")
                
                await query.message.reply_text(
                    f" *Анализ ROI:*\n\n"
                    f" *Затраты:* {format_number(spend)} руб\n"
                    f" *Доход:* {format_number(revenue)} руб\n"
                    f" *ROI:* {roi:.1f}%\n\n"
                    f"{' Отличная окупаемость!' if roi > 100 else ' Положительный ROI' if roi > 0 else ' Убыточно'}",
                    parse_mode='Markdown'
                )
                
            except Exception as e:
                logger.error(f"Ошибка ROI: {e}")
                await send_sticker_func(query.message, "error")
                await query.message.reply_text(f" Ошибка ROI анализа: {str(e)[:50]}", parse_mode='Markdown')
        
        elif callback_data == "cpc":
            logger.info(" Обработка: CPC (после файла)")
            try:
                if 'data_analyzer' not in context.user_data:
                    await query.message.reply_text(" Сначала загрузите файл!")
                    return
                
                analyzer = context.user_data['data_analyzer']
                df = analyzer.df
                
                spend = df['spend'].sum()
                clicks = df['clicks'].sum()
                cpc = spend / clicks if clicks > 0 else 0
                
                # Стикер в зависимости от CPC
                if cpc < 10:
                    await send_sticker_func(query.message, "celebration")
                elif cpc < 50:
                    await send_sticker_func(query.message, "success")
                else:
                    await send_sticker_func(query.message, "error")
                
                await query.message.reply_text(
                    f" *Анализ CPC:*\n\n"
                    f" *Затраты:* {format_number(spend)} руб\n"
                    f" *Клики:* {format_number(clicks)}\n"
                    f" *CPC:* {cpc:.2f} руб\n\n"
                    f"{' Низкая стоимость' if cpc < 10 else ' Средняя стоимость' if cpc < 50 else ' Высокая стоимость'}",
                    parse_mode='Markdown'
                )
                
            except Exception as e:
                logger.error(f"Ошибка CPC: {e}")
                await send_sticker_func(query.message, "error")
                await query.message.reply_text(" Ошибка CPC анализа", parse_mode='Markdown')
        
        elif callback_data == "trends":
            logger.info(" Обработка: Тренды")
            await send_sticker_func(query.message, "trends")
            await show_trends(update, context)
        
        elif callback_data == "stats":
            logger.info(" Обработка: Статистика")
            try:
                if 'data_analyzer' not in context.user_data:
                    await query.message.reply_text(" Сначала загрузите файл!")
                    return
                
                analyzer = context.user_data['data_analyzer']
                df = analyzer.df
                
                await send_sticker_func(query.message, "info")
                
                stats_text = " *Базовая статистика:*\n\n"
                stats_text += f" *Общее:*\n"
                stats_text += f" Строк: {len(df):,}\n"
                stats_text += f" Колонок: {len(df.columns)}\n"
                
                if 'campaign' in df.columns:
                    stats_text += f" Кампаний: {df['campaign'].nunique()}\n"
                
                stats_text += f"\n *Числовые данные:*\n"
                numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
                for col in numeric_cols[:3]:
                    stats_text += f" {col}: от {df[col].min():.0f} до {df[col].max():.0f}\n"
                
                await query.message.reply_text(stats_text, parse_mode='Markdown')
                
            except Exception as e:
                logger.error(f"Ошибка статистики: {e}")
                await send_sticker_func(query.message, "error")
                await query.message.reply_text(" Ошибка статистики", parse_mode='Markdown')
        
        # ГРАФИКИ И ВИЗУАЛИЗАЦИЯ
        elif callback_data == "visualize":
            logger.info(" Обработка: Графики")
            try:
                if 'data_analyzer' not in context.user_data:
                    await query.message.reply_text(" Сначала загрузите файл!")
                    return
                
                if not HAS_CORE_MODULES:
                    await send_sticker_func(query.message, "error")
                    await query.message.reply_text(
                        " *Графики недоступны*\n\n"
                        "Модуль visualizer не установлен.\n"
                        "Установите: pip install matplotlib seaborn",
                        parse_mode='Markdown'
                    )
                    return
                
                analyzer = context.user_data['data_analyzer']
                df = analyzer.df
                
                await send_sticker_func(query.message, "processing")
                await query.message.reply_text(" *Создаю графики...* Это займёт несколько секунд.", parse_mode='Markdown')
                
                visualizer = DataVisualizer()
                
                charts_created = 0
                
                # 1. Распределение бюджета
                try:
                    spend_chart = visualizer.create_spend_distribution_chart(df)
                    if spend_chart:
                        await query.message.reply_photo(
                            photo=spend_chart,
                            caption=" *Распределение бюджета по кампаниям*"
                        )
                        charts_created += 1
                except Exception as e:
                    logger.warning(f"Не удалось создать график распределения: {e}")
                
                # 2. ROI если есть данные
                if 'revenue' in df.columns:
                    try:
                        roi_chart = visualizer.create_roi_comparison_chart(df)
                        if roi_chart:
                            await query.message.reply_photo(
                                photo=roi_chart,
                                caption=" *ROI по кампаниям*\nЗелёный = прибыль, Красный = убыток"
                            )
                            charts_created += 1
                    except Exception as e:
                        logger.warning(f"Не удалось создать график ROI: {e}")
                
                # 3. Воронка конверсий
                try:
                    funnel_chart = visualizer.create_conversion_funnel(df)
                    if funnel_chart:
                        await query.message.reply_photo(
                            photo=funnel_chart,
                            caption=" *Воронка конверсий и ключевые метрики*"
                        )
                        charts_created += 1
                except Exception as e:
                    logger.warning(f"Не удалось создать воронку: {e}")
                
                if charts_created == 0:
                    await send_sticker_func(query.message, "error")
                    await query.message.reply_text(
                        " *Не удалось создать ни одного графика.*\n"
                        "Проверьте, что данные содержат нужные колонки.",
                        parse_mode='Markdown'
                    )
                else:
                    await send_sticker_func(query.message, "celebration")
                    await query.message.reply_text(
                        f" *Создано {charts_created} график(ов)!*\n\n"
                        "Готово! Можно использовать другие функции анализа.",
                        parse_mode='Markdown'
                    )
                
            except Exception as e:
                logger.error(f"Ошибка создания графиков: {e}")
                await send_sticker_func(query.message, "error")
                await query.message.reply_text(f" *Ошибка:* {str(e)[:100]}", parse_mode='Markdown')
        
        elif callback_data == "new_file":
            logger.info(" Обработка: Новый файл")
            if context.user_data:
                context.user_data.clear()
            
            await send_sticker_func(query.message, "hello")
            
            keyboard = [
                [InlineKeyboardButton(" Загрузить файл", callback_data="upload_file")],
                [InlineKeyboardButton(" Пример", callback_data="show_example")],
                [InlineKeyboardButton(" Помощь", callback_data="show_help")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.message.reply_text(
                " *Готов принять новый файл!*\n\n"
                "Нажмите ' Загрузить файл' или просто отправьте файл.",
                parse_mode="Markdown",
                reply_markup=reply_markup
            )
        
        # НЕИЗВЕСТНАЯ КНОПКА
        else:
            logger.warning(f" Неизвестная кнопка: {callback_data}")
            await send_sticker_func(query.message, "info")
            await query.message.reply_text(
                f" *Кнопка '{callback_data}' распознана!*\n"
                f"Функция в разработке.",
                parse_mode='Markdown'
            )
        
        logger.info(f" Кнопка '{callback_data}' успешно обработана")
        
    except Exception as e:
        logger.error(f" КРИТИЧЕСКАЯ ошибка в button_callback: {e}", exc_info=True)
        try:
            await send_sticker_func(query.message, "error")
            await query.message.reply_text(
                " *Произошла ошибка обработки кнопки.*\n"
                "Попробуйте снова или используйте /start",
                parse_mode='Markdown'
            )
        except:
            pass

# ========== ОСТАЛЬНЫЕ ФУНКЦИИ ==========

async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка текстовых сообщений"""
    text = update.message.text
    logger.info(f"Текст от пользователя: {text}")
    
    await send_sticker_func(update.message, "info")
    await update.message.reply_text(
        f" *Вы написали:* '{text}'\n\n"
        f"Используйте /start для главного меню\n"
        f"или отправьте файл для анализа.",
        parse_mode='Markdown'
    )

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик ошибок"""
    logger.error(f"Ошибка бота: {context.error}", exc_info=True)
    
    try:
        if update and update.effective_message:
            await send_sticker_func(update.effective_message, "error")
            await update.effective_message.reply_text(
                " *Произошла ошибка!*\n"
                "Попробуйте перезапустить бота командой /start.",
                parse_mode='Markdown'
            )
    except Exception as e:
        logger.error(f"Ошибка в обработчике ошибок: {e}")

print(" handlers.py загружен - ВСЁ РАБОТАЕТ СО СТИКЕРАМИ!")