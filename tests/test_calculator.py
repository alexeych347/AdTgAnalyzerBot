"""
test_calculator.py - тесты для core/calculator.py
Тестируем расчет ROI, CPC, CPA и других метрик
"""

import sys
import os
import pytest
import pandas as pd

# Добавляем путь к проекту для импорта модулей
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.calculator import MetricsCalculator

class TestMetricsCalculator:
    """Тесты для класса MetricsCalculator"""
    
    def test_cpc_calculation_basic(self):
        """Тест базового расчета CPC"""
        # CPC = spend / clicks
        result = MetricsCalculator.calculate_cpc(1000, 500)
        assert result == 2.0  # 1000 / 500 = 2
        assert isinstance(result, float)
    
    def test_cpc_zero_clicks(self):
        """Тест CPC при нулевых кликах (деление на ноль)"""
        result = MetricsCalculator.calculate_cpc(1000, 0)
        assert result == 0  # Должен вернуть 0, а не ошибку
    
    def test_cpc_zero_spend(self):
        """Тест CPC при нулевых затратах"""
        result = MetricsCalculator.calculate_cpc(0, 500)
        assert result == 0  # 0 / 500 = 0
    
    def test_cpc_negative_values(self):
        """Тест CPC с отрицательными значениями"""
        result = MetricsCalculator.calculate_cpc(-1000, 500)
        assert result == -2.0  # -1000 / 500 = -2
    
    def test_roi_profitable(self):
        """Тест ROI для прибыльной кампании"""
        # ROI = ((revenue - spend) / spend) * 100
        result = MetricsCalculator.calculate_roi(5000, 1000)
        assert result == 400.0  # (5000-1000)/1000*100 = 400%
    
    def test_roi_unprofitable(self):
        """Тест ROI для убыточной кампании"""
        result = MetricsCalculator.calculate_roi(500, 1000)
        assert result == -50.0  # (500-1000)/1000*100 = -50%
    
    def test_roi_break_even(self):
        """Тест ROI при нулевой прибыли"""
        result = MetricsCalculator.calculate_roi(1000, 1000)
        assert result == 0.0  # (1000-1000)/1000*100 = 0%
    
    def test_roi_zero_spend(self):
        """Тест ROI при нулевых затратах"""
        result = MetricsCalculator.calculate_roi(5000, 0)
        assert result == 0  # Должен вернуть 0
    
    def test_cpa_calculation(self):
        """Тест расчета CPA"""
        result = MetricsCalculator.calculate_cpa(1000, 50)
        assert result == 20.0  # 1000 / 50 = 20
    
    def test_cpa_no_conversions(self):
        """Тест CPA без конверсий"""
        result = MetricsCalculator.calculate_cpa(1000, 0)
        assert result == 0  # Должен вернуть 0
    
    def test_calculate_all_metrics_full(self, sample_dataframe):
        """Тест расчета всех метрик для DataFrame"""
        result = MetricsCalculator.calculate_all_metrics(sample_dataframe)
        
        # Проверяем, что добавились новые колонки
        assert 'cpc' in result.columns
        assert 'cpa' in result.columns
        assert 'roi' in result.columns
        
        # Проверяем расчет для первой строки
        first_row = result.iloc[0]
        expected_cpc = 1000 / 500  # 2.0
        expected_cpa = 1000 / 25   # 40.0
        expected_roi = ((5000 - 1000) / 1000) * 100  # 400%
        
        assert abs(first_row['cpc'] - expected_cpc) < 0.01
        assert abs(first_row['cpa'] - expected_cpa) < 0.01
        assert abs(first_row['roi'] - expected_roi) < 0.01
    
    def test_calculate_all_metrics_minimal(self, minimal_dataframe):
        """Тест расчета метрик для минимального DataFrame"""
        result = MetricsCalculator.calculate_all_metrics(minimal_dataframe)
        
        # Должна быть колонка cpc
        assert 'cpc' in result.columns
        
        # Не должно быть cpa и roi, так как нет conversions и revenue
        assert 'cpa' not in result.columns or pd.isna(result['cpa']).all()
        assert 'roi' not in result.columns or pd.isna(result['roi']).all()
    
    def test_edge_cases(self, problem_dataframe):
        """Тест граничных случаев"""
        result = MetricsCalculator.calculate_all_metrics(problem_dataframe)
        
        # Проверяем, что нет ошибок при проблемных данных
        assert not result.empty
        assert 'cpc' in result.columns
        
        # Первая строка: spend=1000, clicks=0  cpc должен быть 0
        assert result.iloc[0]['cpc'] == 0

def test_module_import():
    """Тест, что модуль импортируется без ошибок"""
    from core import calculator
    assert calculator.MetricsCalculator is not None
    
def test_static_methods():
    """Тест, что все статические методы доступны"""
    methods = ['calculate_roi', 'calculate_cpa', 'calculate_cpc', 'calculate_all_metrics']
    for method in methods:
        assert hasattr(MetricsCalculator, method)
        assert callable(getattr(MetricsCalculator, method))

if __name__ == "__main__":
    # Запуск тестов напрямую (для отладки)
    pytest.main([__file__, "-v"])
