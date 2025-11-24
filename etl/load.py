import os
import pandas as pd

def load_data(df: pd.DataFrame = None, output_path: str = "data/final/final_coffee_data.csv"):
    """
    Сохранение финальных обработанных данных в CSV.
    Если DataFrame не передан, читаем из Parquet-файла.
    
    Args:
        df: DataFrame с данными для сохранения
        output_path: путь для сохранения финального CSV файла
    """
    if df is None:
        parquet_path = "data/processed/clean_coffee_data.parquet"
        if not os.path.exists(parquet_path):
            raise FileNotFoundError(f"Файл {parquet_path} не найден!")
        df = pd.read_parquet(parquet_path)
        print(f"Данные прочитаны из Parquet: {df.shape[0]} строк")
    
    # Создание директории для финальных данных
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Сохранение в CSV
    df.to_csv(output_path, index=False, encoding="utf-8")
    
    print(f"Финальные данные сохранены: {output_path}")
    print(f"Всего строк: {df.shape[0]}")
    print(f"Всего столбцов: {df.shape[1]}")
    print("Загрузка завершена успешно")
    
    return df

if __name__ == "__main__":
    load_data()

