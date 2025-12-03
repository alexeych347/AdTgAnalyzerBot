"""
test_integration.py - интеграционные тесты (без visualizer)
"""

import sys
import os
import pytest
import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Импортируем модули (без visualizer)
try:
    from core.calculator import MetricsCalculator
    from core.analyzer import DataAnalyzer
    HAS_ALL_MODULES = True
except ImportError as e:
    print(f"Не удалось импортировать модули: {e}")
    HAS_ALL_MODULES = False

@pytest.mark.skipif(not HAS_ALL_MODULES, reason="Не все модули доступны")
class TestIntegration:
    """Интеграционные тесты (без visualizer)"""
    
    def test_workflow_calculator_analyzer(self, sample_dataframe):
        """Workflow: анализ  расчет метрик"""
        # 1. Анализ данных
        analyzer = DataAnalyzer(data_frame=sample_dataframe)
        summary = analyzer.get_summary()
        
        assert summary['status'] == 'ok'
        assert summary['total_rows'] == 4
        
        # 2. Расчет метрик
        metrics_df = MetricsCalculator.calculate_all_metrics(sample_dataframe)
        
        assert 'cpc' in metrics_df.columns
        assert 'cpa' in metrics_df.columns
        assert 'roi' in metrics_df.columns
        
        # Проверяем конкретные значения
        total_spend = sample_dataframe['spend'].sum()
        total_clicks = sample_dataframe['clicks'].sum()
        expected_avg_cpc = total_spend / total_clicks if total_clicks > 0 else 0
        
        # Проверяем что CPC расчитан правильно
        assert abs(metrics_df['cpc'].mean() - expected_avg_cpc) < 0.01
    
    def test_campaign_analysis_workflow(self, sample_dataframe):
        """Workflow анализа кампаний"""
        # Анализ кампаний
        analyzer = DataAnalyzer(data_frame=sample_dataframe)
        campaign_analysis = analyzer.analyze_campaigns()
        
        # Проверяем, что есть данные по кампаниям
        assert 'Google_Ads' in campaign_analysis
        assert 'Facebook_Ads' in campaign_analysis
        
        # Рассчитываем ROI для каждой кампании
        google_data = sample_dataframe[sample_dataframe['campaign'] == 'Google_Ads']
        facebook_data = sample_dataframe[sample_dataframe['campaign'] == 'Facebook_Ads']
        
        google_roi = MetricsCalculator.calculate_roi(
            google_data['revenue'].sum(),
            google_data['spend'].sum()
        )
        
        facebook_roi = MetricsCalculator.calculate_roi(
            facebook_data['revenue'].sum(),
            facebook_data['spend'].sum()
        )
        
        # ROI должен быть положительным для тестовых данных
        assert google_roi > 0
        assert facebook_roi > 0
    
    def test_edge_cases_integration(self, problem_dataframe):
        """Интеграционные тесты с проблемными данными"""
        # 1. Анализ
        analyzer = DataAnalyzer(data_frame=problem_dataframe)
        summary = analyzer.get_summary()
        assert summary['status'] == 'ok'
        
        # 2. Расчет метрик (не должно быть ошибок)
        metrics_df = MetricsCalculator.calculate_all_metrics(problem_dataframe)
        assert not metrics_df.empty
        
        # Проверяем обработку нулевых значений
        assert 'cpc' in metrics_df.columns

def test_modules_import():
    """Тест импорта модулей (без visualizer)"""
    modules_to_check = [
        'core.calculator',
        'core.analyzer'
    ]
    
    for module_name in modules_to_check:
        try:
            __import__(module_name)
            print(f" Модуль {module_name} импортирован успешно")
        except ImportError as e:
            print(f" Ошибка импорта {module_name}: {e}")
            raise

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
