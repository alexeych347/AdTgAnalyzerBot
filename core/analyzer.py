import pandas as pd

class DataAnalyzer:
    """Анализатор данных рекламных кампаний"""
    
    def __init__(self, file_path):
        self.df = pd.read_csv(file_path)
    
    def calculate_metrics(self):
        """Расчёт основных метрик"""
        return {
            "total_spend": self.df["spend"].sum(),
            "total_clicks": self.df["clicks"].sum(),
            "conversion_rate": (self.df["conversions"].sum() / self.df["clicks"].sum()) * 100
        }
