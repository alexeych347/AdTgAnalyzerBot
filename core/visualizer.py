"""
ВИЗУАЛИЗАТОР ДАННЫХ для Telegram бота
Создаёт графики и диаграммы для анализа рекламных данных
"""
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from io import BytesIO
from typing import Optional, Tuple
import logging

logger = logging.getLogger(__name__)

class DataVisualizer:
    """Класс для создания визуализаций рекламных данных"""
    
    def __init__(self, style: str = 'default'):
        """
        Инициализация визуализатора
        
        Args:
            style: Стиль matplotlib ('default', 'ggplot', 'bmh', 'dark_background', 'seaborn-v0_8')
        """
        try:
            # Пробуем установить стиль
            plt.style.use(style)
        except:
            # Если стиль не найден, используем default
            plt.style.use('default')
            logger.warning(f"Стиль '{style}' не найден, использую 'default'")
        
        try:
            # Пробуем установить палитру seaborn если есть
            sns.set_palette("husl")
        except:
            logger.warning("Не удалось установить палитру seaborn")
        
        self.figsize = (10, 6)
    
    def create_spend_distribution_chart(self, df: pd.DataFrame) -> BytesIO:
        """
        Создаёт график распределения бюджета по кампаниям
        
        Args:
            df: DataFrame с данными
            
        Returns:
            BytesIO объект с изображением PNG
        """
        try:
            logger.info("Создание графика распределения бюджета")
            
            # Группируем по кампаниям
            campaign_spend = df.groupby('campaign')['spend'].sum().sort_values(ascending=False)
            
            if len(campaign_spend) == 0:
                logger.warning("Нет данных для графика распределения")
                return None
            
            # Создаём фигуру
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
            
            # 1. Круговая диаграмма
            if len(campaign_spend) <= 8:
                ax1.pie(campaign_spend.values, labels=campaign_spend.index, 
                       autopct='%1.1f%%', startangle=90, textprops={'fontsize': 9})
                ax1.set_title('Распределение бюджета', fontsize=12, fontweight='bold')
            else:
                top_8 = campaign_spend.head(8)
                ax1.pie(top_8.values, labels=top_8.index, 
                       autopct='%1.1f%%', startangle=90, textprops={'fontsize': 8})
                ax1.set_title('Топ-8 кампаний по бюджету', fontsize=12, fontweight='bold')
            
            # 2. Столбчатая диаграмма
            bars = ax2.bar(range(len(campaign_spend)), campaign_spend.values, color='skyblue')
            ax2.set_title('Бюджет по кампаниям', fontsize=12, fontweight='bold')
            ax2.set_xlabel('Кампании')
            ax2.set_ylabel('Затраты, руб')
            
            if len(campaign_spend) <= 10:
                ax2.set_xticks(range(len(campaign_spend)))
                ax2.set_xticklabels(campaign_spend.index, rotation=45, ha='right', fontsize=9)
            else:
                ax2.set_xticks([])
                ax2.text(0.5, -0.1, f'Всего кампаний: {len(campaign_spend)}', 
                        transform=ax2.transAxes, ha='center')
            
            # Добавляем значения на столбцы
            for i, bar in enumerate(bars):
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:,.0f}', ha='center', va='bottom', fontsize=8)
            
            plt.suptitle('📊 Анализ распределения бюджета', fontsize=14, fontweight='bold')
            plt.tight_layout()
            
            # Сохраняем в буфер
            buf = self._save_figure_to_buffer(fig)
            return buf
            
        except Exception as e:
            logger.error(f"Ошибка создания графика распределения: {e}")
            return None
    
    def create_roi_comparison_chart(self, df: pd.DataFrame) -> Optional[BytesIO]:
        """
        Создаёт график сравнения ROI по кампаниям
        
        Args:
            df: DataFrame с данными
            
        Returns:
            BytesIO объект или None если нет данных о доходе
        """
        try:
            if 'revenue' not in df.columns:
                logger.warning("Нет данных о доходе для ROI анализа")
                return None
            
            logger.info("Создание графика ROI")
            
            # Рассчитываем ROI по кампаниям
            campaign_stats = df.groupby('campaign').agg({
                'spend': 'sum',
                'revenue': 'sum'
            })
            
            campaign_stats['roi'] = ((campaign_stats['revenue'] - campaign_stats['spend']) / 
                                    campaign_stats['spend']) * 100
            
            campaign_stats = campaign_stats.sort_values('roi', ascending=False)
            
            if len(campaign_stats) == 0:
                return None
            
            # Создаём график
            fig, ax = plt.subplots(figsize=self.figsize)
            
            colors = ['green' if x > 0 else 'red' for x in campaign_stats['roi']]
            bars = ax.bar(campaign_stats.index, campaign_stats['roi'], color=colors)
            
            ax.set_title('📈 ROI по кампаниям', fontsize=14, fontweight='bold')
            ax.set_xlabel('Кампания')
            ax.set_ylabel('ROI (%)')
            ax.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
            ax.axhline(y=100, color='green', linestyle='--', linewidth=1, alpha=0.5, label='100% ROI')
            
            if len(campaign_stats) <= 8:
                ax.set_xticks(range(len(campaign_stats)))
                ax.set_xticklabels(campaign_stats.index, rotation=45, ha='right', fontsize=9)
            else:
                ax.set_xticks(range(len(campaign_stats)))
                ax.set_xticklabels(range(1, len(campaign_stats) + 1))
                ax.set_xlabel('Кампании (пронумерованы)')
            
            # Добавляем значения
            for bar in bars:
                height = bar.get_height()
                va = 'bottom' if height >= 0 else 'top'
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{height:.1f}%', ha='center', va=va, fontsize=8)
            
            ax.legend()
            ax.grid(axis='y', alpha=0.3)
            plt.tight_layout()
            
            buf = self._save_figure_to_buffer(fig)
            return buf
            
        except Exception as e:
            logger.error(f"Ошибка создания графика ROI: {e}")
            return None
    
    def create_conversion_funnel(self, df: pd.DataFrame) -> BytesIO:
        """
        Создаёт воронку конверсий
        
        Args:
            df: DataFrame с данными
            
        Returns:
            BytesIO объект с изображением
        """
        try:
            logger.info("Создание воронки конверсий")
            
            # Рассчитываем метрики
            total_clicks = df['clicks'].sum()
            total_spend = df['spend'].sum()
            
            conversions = df['conversions'].sum() if 'conversions' in df.columns else 0
            revenue = df['revenue'].sum() if 'revenue' in df.columns else 0
            
            cpc = total_spend / total_clicks if total_clicks > 0 else 0
            conversion_rate = (conversions / total_clicks * 100) if total_clicks > 0 else 0
            
            # Создаём воронку
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
            
            # 1. Воронка
            stages = ['Клики', 'Конверсии']
            values = [total_clicks, conversions]
            
            if max(values) > 0:
                norm_values = [v/max(values) for v in values]
                
                for i, (stage, val, norm_val) in enumerate(zip(stages, values, norm_values)):
                    width = 0.8 * norm_val
                    ax1.barh(i, width, color='skyblue' if i == 0 else 'lightgreen')
                    ax1.text(width + 0.01, i, f'{int(val):,}', va='center', fontsize=10)
            else:
                ax1.text(0.5, 0.5, 'Нет данных', ha='center', va='center', fontsize=12)
            
            ax1.set_yticks(range(len(stages)))
            ax1.set_yticklabels(stages, fontsize=11)
            ax1.set_xlim(0, 1.1)
            ax1.set_title('📊 Воронка конверсий', fontsize=12, fontweight='bold')
            ax1.invert_yaxis()
            
            # 2. Ключевые метрики
            metrics_data = {
                'CPC': f'{cpc:.2f} руб',
                'Конверсия': f'{conversion_rate:.1f}%',
                'Затраты': f'{total_spend:,.0f} руб',
                'Доход': f'{revenue:,.0f} руб' if revenue > 0 else 'Нет данных'
            }
            
            y_pos = range(len(metrics_data))
            ax2.barh(y_pos, [1] * len(metrics_data), color='lightgray')
            
            for i, (metric, value) in enumerate(metrics_data.items()):
                ax2.text(0.5, i, f'{metric}: {value}', 
                        va='center', ha='center', fontsize=10, fontweight='bold',
                        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            
            ax2.set_yticks([])
            ax2.set_xlim(0, 1)
            ax2.set_title('📈 Ключевые метрики', fontsize=12, fontweight='bold')
            ax2.axis('off')
            
            plt.suptitle('🎯 Анализ эффективности', fontsize=14, fontweight='bold')
            plt.tight_layout()
            
            buf = self._save_figure_to_buffer(fig)
            return buf
            
        except Exception as e:
            logger.error(f"Ошибка создания воронки: {e}")
            # Создаём простой график в случае ошибки
            return self._create_simple_chart("Ошибка создания воронки")
    
    def _save_figure_to_buffer(self, fig) -> BytesIO:
        """
        Сохраняет фигуру в буфер BytesIO
        
        Args:
            fig: matplotlib Figure
            
        Returns:
            BytesIO объект с PNG изображением
        """
        buf = BytesIO()
        try:
            fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            plt.close(fig)
            buf.seek(0)
            return buf
        except Exception as e:
            logger.error(f"Ошибка сохранения графика: {e}")
            return None
    
    def _create_simple_chart(self, message: str) -> BytesIO:
        """Создаёт простой график с сообщением об ошибке"""
        try:
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.text(0.5, 0.5, message, 
                   ha='center', va='center', fontsize=12,
                   bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
            ax.axis('off')
            ax.set_title('📊 График', fontsize=14, fontweight='bold')
            
            buf = BytesIO()
            fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            plt.close(fig)
            buf.seek(0)
            return buf
        except:
            return None
    
    def create_summary_dashboard(self, df: pd.DataFrame) -> list:
        """
        Создаёт набор графиков для дашборда
        
        Args:
            df: DataFrame с данными
            
        Returns:
            Список BytesIO объектов с графиками
        """
        charts = []
        
        try:
            # 1. Распределение бюджета
            spend_chart = self.create_spend_distribution_chart(df)
            if spend_chart:
                charts.append(('Распределение бюджета', spend_chart))
            
            # 2. ROI если есть данные
            if 'revenue' in df.columns:
                roi_chart = self.create_roi_comparison_chart(df)
                if roi_chart:
                    charts.append(('ROI анализ', roi_chart))
            
            # 3. Воронка конверсий
            funnel_chart = self.create_conversion_funnel(df)
            if funnel_chart:
                charts.append(('Воронка конверсий', funnel_chart))
            
            logger.info(f"Создано {len(charts)} графиков для дашборда")
            
        except Exception as e:
            logger.error(f"Ошибка создания дашборда: {e}")
        
        return charts