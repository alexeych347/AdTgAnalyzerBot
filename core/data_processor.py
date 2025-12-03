class DataProcessor:
    """Обработчик данных"""
    
    def __init__(self, file_path=None):
        self.file_path = file_path
    
    def process_csv(self, file_path):
        """Обработка CSV файла"""
        import pandas as pd
        return pd.read_csv(file_path)
    
    def validate_data(self, df):
        """Валидация данных"""
        required = ['campaign', 'spend', 'clicks']
        missing = [col for col in required if col not in df.columns]
        
        if missing:
            return False, f"Отсутствуют колонки: {missing}"
        
        return True, "Данные валидны"
