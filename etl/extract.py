import pandas as pd
import os

RAW_DIR = "data/raw"

def extract_data(source_file: str = "data/Coffee-modified.csv") -> pd.DataFrame:
    """
    Загрузка данных о кофе из локального CSV-файла.
    
    Аргументы:
        source_file: путь к CSV-файлу с данными о кофе
    
    Возвращает:
        pd.DataFrame после успешной загрузки
    """
    if not os.path.exists(source_file):
        raise FileNotFoundError(f"Файл {source_file} не найден!")
    
    try:
        df = pd.read_csv(source_file)
    except Exception as e:
        raise RuntimeError(f"Ошибка при загрузке файла: {e}")
    
    if df.empty:
        raise ValueError("Файл пустой!")
    
    print(f"Загружено {df.shape[0]} строк и {df.shape[1]} столбцов")
    
    # Создание директории для сохранения сырых данных
    os.makedirs(RAW_DIR, exist_ok=True)
    output_path = os.path.join(RAW_DIR, "raw_coffee_data.csv")
    df.to_csv(output_path, index=False)
    
    print(f"Данные успешно сохранены в {output_path}")
    return df

if __name__ == "__main__":
    df = extract_data()
    print("Первые 5 строк данных:")
    print(df.head())
    print("Информация о столбцах:")
    print(df.info())

