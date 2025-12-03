"""
test_analyzer.py - тесты для core/analyzer.py
"""

import sys
import os
import pytest
import pandas as pd
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.analyzer import DataAnalyzer, create_analyzer

class TestDataAnalyzer:
    """Тесты для DataAnalyzer"""
    
    def test_creation_with_dataframe(self, sample_dataframe):
        """Тест создания анализатора с DataFrame"""
        analyzer = DataAnalyzer(data_frame=sample_dataframe)
        assert analyzer is not None
        assert not analyzer.is_empty()
        assert analyzer.df.shape == (4, 7)
    
    def test_creation_empty(self):
        """Тест создания пустого анализатора"""
        analyzer = DataAnalyzer()
        assert analyzer.is_empty()
        assert analyzer.df.empty
    
    def test_set_data(self, sample_dataframe):
        """Тест установки данных"""
        analyzer = DataAnalyzer()
        assert analyzer.is_empty()
        
        analyzer.set_data(sample_dataframe)
        assert not analyzer.is_empty()
        assert analyzer.df.shape == sample_dataframe.shape
    
    def test_get_summary(self, sample_dataframe):
        """Тест получения сводки"""
        analyzer = DataAnalyzer(data_frame=sample_dataframe)
        summary = analyzer.get_summary()
        
        assert summary['status'] == 'ok'
        assert summary['total_rows'] == 4
        assert summary['total_campaigns'] == 2
        assert 'columns' in summary
        assert 'data_types' in summary
        
        # Проверяем числовые статистики
        assert 'spend_sum' in summary
        assert summary['spend_sum'] == 4500.0  # 1000+1500+800+1200
    
    def test_get_summary_empty(self):
        """Тест сводки для пустого анализатора"""
        analyzer = DataAnalyzer()
        summary = analyzer.get_summary()
        
        assert summary['status'] == 'empty'
        assert 'message' in summary
    
    def test_analyze_campaigns(self, sample_dataframe):
        """Тест анализа кампаний"""
        analyzer = DataAnalyzer(data_frame=sample_dataframe)
        analysis = analyzer.analyze_campaigns()
        
        assert 'Google_Ads' in analysis
        assert 'Facebook_Ads' in analysis
        
        google_stats = analysis['Google_Ads']
        assert google_stats['rows'] == 2
        assert google_stats['spend_total'] == 2500.0  # 1000+1500
        assert google_stats['clicks_total'] == 1250   # 500+750
        assert google_stats['conversions_total'] == 65  # 25+40
        assert google_stats['revenue_total'] == 12500.0  # 5000+7500
    
    def test_analyze_campaigns_no_campaign_column(self):
        """Тест анализа без колонки campaign"""
        df = pd.DataFrame({'spend': [100], 'clicks': [50]})
        analyzer = DataAnalyzer(data_frame=df)
        analysis = analyzer.analyze_campaigns()
        
        assert 'error' in analysis
    
    def test_get_sample_data(self, sample_dataframe):
        """Тест получения примеров данных"""
        analyzer = DataAnalyzer(data_frame=sample_dataframe)
        sample = analyzer.get_sample_data(n=2)
        
        assert 'sample' in sample
        assert 'total_rows' in sample
        assert len(sample['sample']) == 2
        assert sample['total_rows'] == 4
    
    def test_load_from_csv(self, sample_csv_file):
        """Тест загрузки из CSV файла"""
        analyzer = DataAnalyzer(file_path=sample_csv_file)
        # Note: В текущей реализации нужно вызвать load_from_file
        success = analyzer.load_from_file(sample_csv_file)
        
        assert success == True
        assert not analyzer.is_empty()
        assert analyzer.df.shape == (4, 7)
    
    def test_load_invalid_file(self):
        """Тест загрузки несуществующего файла"""
        analyzer = DataAnalyzer(file_path='несуществующий_файл.csv')
        success = analyzer.load_from_file('несуществующий_файл.csv')
        
        assert success == False

class TestCreateAnalyzerFunction:
    """Тесты для функции-помощника create_analyzer"""
    
    def test_create_with_dataframe(self, sample_dataframe):
        """Тест создания через функцию с DataFrame"""
        analyzer = create_analyzer(data_frame=sample_dataframe)
        assert isinstance(analyzer, DataAnalyzer)
        assert not analyzer.is_empty()
    
    def test_create_with_file(self, sample_csv_file):
        """Тест создания через функцию с файлом"""
        analyzer = create_analyzer(file_path=sample_csv_file)
        # Нужно загрузить данные
        analyzer.load_from_file(sample_csv_file)
        assert isinstance(analyzer, DataAnalyzer)
        assert not analyzer.is_empty()
    
    def test_create_empty(self):
        """Тест создания пустого анализатора"""
        analyzer = create_analyzer()
        assert isinstance(analyzer, DataAnalyzer)
        assert analyzer.is_empty()

def test_import():
    """Тест импорта модуля"""
    from core import analyzer
    assert analyzer.DataAnalyzer is not None
    assert analyzer.create_analyzer is not None

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
