"""
Модуль для расчёта метрик рекламных кампаний
"""

import pandas as pd

class MetricsCalculator:
    """Калькулятор метрик эффективности рекламы"""
    
    @staticmethod
    def calculate_roi(revenue: float, spend: float) -> float:
        """Расчёт Return on Investment (ROI)"""
        if spend == 0:
            return 0
        return ((revenue - spend) / spend) * 100
    
    @staticmethod
    def calculate_cpa(spend: float, conversions: float) -> float:
        """Расчёт Cost Per Action (CPA)"""
        if conversions == 0:
            return 0
        return spend / conversions
    
    @staticmethod
    def calculate_cpc(spend: float, clicks: float) -> float:
        """Расчёт Cost Per Click (CPC)"""
        if clicks == 0:
            return 0
        return spend / clicks
    
    @staticmethod
    def calculate_all_metrics(df: pd.DataFrame) -> pd.DataFrame:
        """Расчёт всех метрик для DataFrame"""
        result = df.copy()
        
        if 'spend' in df.columns and 'clicks' in df.columns:
            result['cpc'] = result.apply(
                lambda row: MetricsCalculator.calculate_cpc(row['spend'], row['clicks']), 
                axis=1
            )
        
        if 'spend' in df.columns and 'conversions' in df.columns:
            result['cpa'] = result.apply(
                lambda row: MetricsCalculator.calculate_cpa(row['spend'], row['conversions']), 
                axis=1
            )
        
        if 'revenue' in df.columns and 'spend' in df.columns:
            result['roi'] = result.apply(
                lambda row: MetricsCalculator.calculate_roi(row['revenue'], row['spend']), 
                axis=1
            )
        
        return result
