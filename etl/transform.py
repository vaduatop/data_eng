import pandas as pd
import numpy as np
import os

def transform_data(df: pd.DataFrame, output_path: str = "data/processed/clean_coffee_data.csv") -> pd.DataFrame:
    """
    Очистка и преобразование данных о кофе + валидация.
    
    Args:
        df: исходный DataFrame
        output_path: путь для сохранения очищенных данных (CSV и Parquet)
    
    Returns:
        pd.DataFrame после очистки
    """
    original_rows = df.shape[0]
    
    df.columns = [c.strip().replace(".", "_").lower() for c in df.columns]
    
    print(f"Столбцы после переименования: {df.columns.tolist()}")
    
    text_cols = df.select_dtypes(include='object').columns.tolist()
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()
    
    # Заполнение пропусков в текстовых столбцах
    for col in text_cols:
        df[col] = df[col].replace({'nan': 'unknown', 'None': 'unknown', '': 'unknown'}).fillna('unknown')
    
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
    
    # Столбцы оценки качества кофе (должны быть в диапазоне 0-10)
    quality_cols = ['aroma', 'flavor', 'aftertaste', 'acidity', 'body', 'balance', 
                    'uniformity', 'clean_cup', 'sweetness', 'cupper_points']
    
    for col in quality_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            df.loc[(df[col] < 0) | (df[col] > 10), col] = np.nan
            df[col] = df[col].fillna(df[col].median())
    
    # Total Cup Points должен быть в диапазоне 0-100
    if 'total_cup_points' in df.columns:
        df['total_cup_points'] = pd.to_numeric(df['total_cup_points'], errors='coerce')
        df.loc[(df['total_cup_points'] < 0) | (df['total_cup_points'] > 100), 'total_cup_points'] = np.nan
        df['total_cup_points'] = df['total_cup_points'].fillna(df['total_cup_points'].median())
    
    # Moisture должна быть в разумных пределах (обычно 0-1 или 0-20%)
    if 'moisture' in df.columns:
        df['moisture'] = pd.to_numeric(df['moisture'], errors='coerce')
        df.loc[(df['moisture'] < 0) | (df['moisture'] > 1), 'moisture'] = np.nan
        df['moisture'] = df['moisture'].fillna(df['moisture'].median())
    
    # Обработка высоты выращивания
    altitude_cols = ['altitude_low_meters', 'altitude_high_meters', 'altitude_mean_meters']
    for col in altitude_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            df.loc[(df[col] < 0) | (df[col] > 5000), col] = np.nan
            df[col] = df[col].fillna(df[col].median())
    
    # Обработка дефектов
    defect_cols = ['category_one_defects', 'quakers', 'category_two_defects']
    for col in defect_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            df[col] = df[col].fillna(0)
    
    # Обработка количества мешков и веса
    if 'number_of_bags' in df.columns:
        df['number_of_bags'] = pd.to_numeric(df['number_of_bags'], errors='coerce')
        df['number_of_bags'] = df['number_of_bags'].fillna(0)
    
    date_cols = ['grading_date', 'expiration']
    for col in date_cols:
        if col in df.columns:
            try:
                df[col] = pd.to_datetime(df[col], errors='coerce')
            except:
                pass
    
    df = df.drop_duplicates()
    
    print(f"Данные очищены: исходно {original_rows} строк, после очистки {df.shape[0]} строк")
    
    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        df.to_csv(output_path, index=False, encoding="utf-8")
        print(f"Очищенные данные сохранены в CSV: {output_path}")
        
        parquet_path = os.path.splitext(output_path)[0] + ".parquet"
        df.to_parquet(parquet_path, index=False)
        print(f"Очищенные данные сохранены в Parquet: {parquet_path}")
    
    print()
    print("Валидация выходных параметров:")
    print(f"- Количество строк: {df.shape[0]}")
    print(f"- Количество колонок: {df.shape[1]}")
    print()
    print("Первые 5 строк:")
    print(df.head())
    print()
    print("Количество пропусков по колонкам:")
    missing = df.isna().sum()
    if missing.sum() > 0:
        print(missing[missing > 0])
    else:
        print("Пропусков нет!")
    
    return df

if __name__ == "__main__":
    df = pd.read_csv("data/raw/raw_coffee_data.csv")
    df_clean = transform_data(df)

