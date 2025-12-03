"""
conftest.py - общие фикстуры для тестов
Фикстуры - это функции, которые подготавливают данные для тестов
"""

import pytest
import pandas as pd
import tempfile
import os
from pathlib import Path

@pytest.fixture
def sample_dataframe():
    """Фикстура: тестовый DataFrame с рекламными данными"""
    data = {
        'campaign': ['Google_Ads', 'Google_Ads', 'Facebook_Ads', 'Facebook_Ads'],
        'date': ['2024-01-01', '2024-01-02', '2024-01-01', '2024-01-02'],
        'channel': ['Google', 'Google', 'Facebook', 'Facebook'],
        'spend': [1000.0, 1500.0, 800.0, 1200.0],
        'clicks': [500, 750, 400, 600],
        'conversions': [25, 40, 20, 35],
        'revenue': [5000.0, 7500.0, 4000.0, 7000.0]
    }
    return pd.DataFrame(data)

@pytest.fixture
def sample_csv_file(sample_dataframe):
    """Фикстура: создает временный CSV файл"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
        sample_dataframe.to_csv(f.name, index=False)
        file_path = f.name
    
    yield file_path  # Отдаем путь к файлу тесту
    
    # После теста удаляем файл
    os.unlink(file_path)

@pytest.fixture
def sample_excel_file(sample_dataframe):
    """Фикстура: создает временный Excel файл"""
    with tempfile.NamedTemporaryFile(mode='wb', suffix='.xlsx', delete=False) as f:
        sample_dataframe.to_excel(f.name, index=False)
        file_path = f.name
    
    yield file_path
    os.unlink(file_path)

@pytest.fixture
def minimal_dataframe():
    """Фикстура: минимальный DataFrame (только обязательные колонки)"""
    return pd.DataFrame({
        'campaign': ['Campaign_A', 'Campaign_B'],
        'spend': [100.0, 200.0],
        'clicks': [50, 100]
    })

@pytest.fixture
def problem_dataframe():
    """Фикстура: DataFrame с проблемными данными для тестирования"""
    return pd.DataFrame({
        'campaign': ['Test', 'Test', 'Test'],
        'spend': [1000, 0, -500],  # Отрицательное значение
        'clicks': [0, 100, 50],    # Нулевые клики
        'conversions': [0, 0, 0]   # Нет конверсий
    })
