"""
Модуль анализа данных рекламных кампаний
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)

class DataAnalyzer:
    """Анализатор данных рекламных кампаний"""
    
    def __init__(self, file_path: Optional[str] = None, data_frame: Optional[pd.DataFrame] = None):
        """
        Инициализация анализатора
        
        Args:
            file_path: путь к CSV/Excel файлу (опционально)
            data_frame: готовый DataFrame (опционально)
        """
        self.df = None
        
        if data_frame is not None:
            self.df = data_frame
            self._validate_data()
        elif file_path is not None:
            self.load_from_file(file_path)
        else:
            # Создаём пустой анализатор
            self.df = pd.DataFrame()
            logger.info("Создан пустой DataAnalyzer")
    
    def load_from_file(self, file_path: str) -> bool:
        """Загрузка данных из файла"""
        try:
            if file_path.endswith('.csv'):
                self.df = pd.read_csv(file_path)
            elif file_path.endswith(('.xlsx', '.xls')):
                self.df = pd.read_excel(file_path)
            else:
                raise ValueError("Поддерживаются только CSV и Excel файлы")
            
            self._validate_data()
            logger.info(f"Данные загружены из {file_path}, строк: {len(self.df)}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка загрузки файла {file_path}: {e}")
            return False
    
    def _validate_data(self) -> None:
        """Валидация данных (базовая проверка)"""
        if self.df is None or len(self.df) == 0:
            return
        
        # Проверяем минимальные требования
        if 'campaign' not in self.df.columns:
            logger.warning("Столбец 'campaign' не найден в данных")
    
    def set_data(self, data_frame: pd.DataFrame) -> None:
        """Установка данных через DataFrame"""
        self.df = data_frame
        self._validate_data()
    
    def get_summary(self) -> Dict[str, Any]:
        """Базовая сводка по данным"""
        if self.df is None or len(self.df) == 0:
            return {"status": "empty", "message": "Нет данных для анализа"}
        
        summary = {
            "status": "ok",
            "total_rows": len(self.df),
            "total_campaigns": self.df['campaign'].nunique() if 'campaign' in self.df.columns else 0,
            "columns": list(self.df.columns),
            "data_types": {col: str(self.df[col].dtype) for col in self.df.columns}
        }
        
        # Добавляем числовые статистики
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            summary[f"{col}_sum"] = float(self.df[col].sum())
            summary[f"{col}_mean"] = float(self.df[col].mean())
        
        return summary
    
    def analyze_campaigns(self) -> Dict[str, Any]:
        """Анализ кампаний"""
        if self.df is None or len(self.df) == 0 or 'campaign' not in self.df.columns:
            return {"error": "Нет данных о кампаниях"}
        
        analysis = {}
        
        # Группировка по кампаниям
        campaign_groups = self.df.groupby('campaign')
        
        for campaign, group in campaign_groups:
            campaign_data = {
                "rows": len(group),
                "spend_total": float(group['spend'].sum()) if 'spend' in group.columns else None,
                "clicks_total": int(group['clicks'].sum()) if 'clicks' in group.columns else None,
            }
            
            if 'conversions' in group.columns:
                campaign_data["conversions_total"] = int(group['conversions'].sum())
            
            if 'revenue' in group.columns:
                campaign_data["revenue_total"] = float(group['revenue'].sum())
            
            analysis[campaign] = campaign_data
        
        return analysis
    
    def get_sample_data(self, n: int = 5) -> Dict:
        """Получить пример данных"""
        if self.df is None or len(self.df) == 0:
            return {"sample": [], "message": "Нет данных"}
        
        sample = self.df.head(n).to_dict('records')
        return {"sample": sample, "total_rows": len(self.df)}
    
    def is_empty(self) -> bool:
        """Проверка, пуст ли анализатор"""
        return self.df is None or len(self.df) == 0

# Функция для быстрого создания
def create_analyzer(file_path: Optional[str] = None, data_frame: Optional[pd.DataFrame] = None) -> DataAnalyzer:
    """Создать анализатор данных"""
    return DataAnalyzer(file_path=file_path, data_frame=data_frame)
