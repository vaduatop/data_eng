#!/usr/bin/env python3
"""
ETL Конвейер для анализа качества кофе
Поддерживает загрузку данных из локальных файлов и Google Drive
"""

import sys
import os
import argparse
import re
from pathlib import Path
from dotenv import load_dotenv
import gdown

from extract import extract_data
from transform import transform_data
from load import load_data


def download_from_gdrive(url: str, output_path: str = "data/downloaded_data.csv") -> str:
    """
    Загружает файл с Google Drive по URL.
    
    Args:
        url: URL файла на Google Drive (поддерживает форматы view и file/d/)
        output_path: Путь для сохранения загруженного файла
        
    Returns:
        str: Путь к загруженному файлу
    """
    print(f"Загрузка данных с Google Drive: {url}")
    
    # Извлекаем file_id из URL
    file_id = None
    
    # Шаблоны URL Google Drive
    patterns = [
        r'drive\.google\.com/file/d/([a-zA-Z0-9_-]+)',
        r'drive\.google\.com/open\?id=([a-zA-Z0-9_-]+)',
        r'docs\.google\.com/.*[?&]id=([a-zA-Z0-9_-]+)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            file_id = match.group(1)
            break
    
    if not file_id:
        raise ValueError(f"Не удалось извлечь file_id из URL: {url}")
    
    # Создаём директорию для загрузки, если её нет
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    
    # Формируем URL для загрузки
    download_url = f"https://drive.google.com/uc?id={file_id}"
    
    # Загружаем файл
    gdown.download(download_url, output_path, quiet=False)
    
    if not os.path.exists(output_path):
        raise FileNotFoundError(f"Не удалось загрузить файл в {output_path}")
    
    print(f"Файл успешно загружен: {output_path}")
    return output_path


def setup_argparse() -> argparse.ArgumentParser:
    """Настройка CLI интерфейса"""
    parser = argparse.ArgumentParser(
        description="ETL конвейер для обработки и анализа данных о качестве кофе",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  %(prog)s                                    # Использовать настройки из .env
  %(prog)s --local data/Coffee.csv           # Загрузить локальный файл
  %(prog)s --gdrive "https://drive.google.com/file/d/FILE_ID/view"
  %(prog)s --extract-only                    # Только извлечение данных
  %(prog)s --transform-only                  # Только трансформация
  %(prog)s --load-only                       # Только загрузка в БД
        """
    )
    
    # Источник данных
    source_group = parser.add_mutually_exclusive_group()
    source_group.add_argument(
        '-l', '--local',
        metavar='PATH',
        help='Путь к локальному CSV файлу'
    )
    source_group.add_argument(
        '-g', '--gdrive',
        metavar='URL',
        help='URL файла на Google Drive'
    )
    source_group.add_argument(
        '--use-env',
        action='store_true',
        default=False,
        help='Использовать настройки из файла .env (по умолчанию)'
    )
    
    # Этапы выполнения
    stage_group = parser.add_argument_group('этапы выполнения')
    stage_group.add_argument(
        '--extract-only',
        action='store_true',
        help='Выполнить только этап извлечения данных (Extract)'
    )
    stage_group.add_argument(
        '--transform-only',
        action='store_true',
        help='Выполнить только этап трансформации (Transform)'
    )
    stage_group.add_argument(
        '--load-only',
        action='store_true',
        help='Выполнить только этап загрузки (Load)'
    )
    
    # Дополнительные опции
    parser.add_argument(
        '-o', '--output',
        metavar='PATH',
        help='Путь для сохранения загруженного файла (для --gdrive)'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Подробный вывод'
    )
    parser.add_argument(
        '--version',
        action='version',
        version='%(prog)s 1.0.0'
    )
    
    return parser


def main():
    """
    Главный конвейер ETL для обработки данных о кофе.
    """
    # Загружаем переменные окружения из .env
    load_dotenv()
    
    # Настраиваем CLI
    parser = setup_argparse()
    args = parser.parse_args()
    
    print("=" * 70)
    print("ETL КОНВЕЙЕР ДЛЯ АНАЛИЗА КАЧЕСТВА КОФЕ")
    print("=" * 70)
    
    # Определяем источник данных
    source_file = None
    
    if args.local:
        source_file = args.local
        print(f"Источник: локальный файл ({source_file})")
    elif args.gdrive:
        print(f"Источник: Google Drive")
        output_path = args.output or "data/downloaded_data.csv"
        try:
            source_file = download_from_gdrive(args.gdrive, output_path)
        except Exception as e:
            print(f"Ошибка загрузки с Google Drive: {e}")
            sys.exit(1)
    else:
        # Используем настройки из .env
        dataset_url = os.getenv('DATASET_URL')
        local_path = os.getenv('LOCAL_DATA_PATH', 'data/Coffee-modified.csv')
        
        if dataset_url and dataset_url.strip():
            print(f"Источник: Google Drive (из .env)")
            output_path = args.output or local_path
            try:
                source_file = download_from_gdrive(dataset_url, output_path)
            except Exception as e:
                print(f"Ошибка загрузки с Google Drive: {e}")
                print(f"Попытка использовать локальный файл: {local_path}")
                source_file = local_path
        else:
            source_file = local_path
            print(f"Источник: локальный файл по умолчанию ({source_file})")
    
    # Проверка существования файла
    if not os.path.exists(source_file):
        print()
        print("=" * 70)
        print(f"ОШИБКА: файл {source_file} не найден!")
        print("=" * 70)
        print()
        print("Использование:")
        print("  python etl/main.py --local <путь_к_файлу>")
        print("  python etl/main.py --gdrive <URL_Google_Drive>")
        print("  python etl/main.py --help  (для подробной справки)")
        sys.exit(1)
    
    try:
        # Определяем, какие этапы выполнять
        run_extract = not (args.transform_only or args.load_only)
        run_transform = not (args.extract_only or args.load_only)
        run_load = not (args.extract_only or args.transform_only)
        
        df_raw = None
        df_clean = None
        
        # ========== EXTRACT ==========
        if run_extract:
            print()
            print("=" * 70)
            print("ЭТАП 1: ИЗВЛЕЧЕНИЕ ДАННЫХ (EXTRACT)")
            print("=" * 70)
            df_raw = extract_data(source_file)
            
            if args.extract_only:
                print()
                print("=" * 70)
                print("ЭТАП ИЗВЛЕЧЕНИЯ ЗАВЕРШЁН!")
                print("=" * 70)
                return
        
        # ========== TRANSFORM ==========
        if run_transform:
            print()
            print("=" * 70)
            print("ЭТАП 2: ПРЕОБРАЗОВАНИЕ И ОЧИСТКА (TRANSFORM)")
            print("=" * 70)
            
            if df_raw is None and args.transform_only:
                # Если запущена только трансформация, читаем из raw
                raw_path = "data/raw/raw_coffee_data.csv"
                if not os.path.exists(raw_path):
                    print(f"Ошибка: файл {raw_path} не найден!")
                    print("Сначала запустите этап извлечения: python etl/main.py --extract-only")
                    sys.exit(1)
                df_raw = extract_data(raw_path)
            
            df_clean = transform_data(df_raw)
            
            if args.transform_only:
                print()
                print("=" * 70)
                print("ЭТАП ТРАНСФОРМАЦИИ ЗАВЕРШЁН!")
                print("=" * 70)
                return
        
        # ========== LOAD ==========
        if run_load:
            print()
            print("=" * 70)
            print("ЭТАП 3: СОХРАНЕНИЕ ФИНАЛЬНЫХ ДАННЫХ (LOAD)")
            print("=" * 70)
            
            if df_clean is None and args.load_only:
                # Если запущена только загрузка, данные будут прочитаны в load_data
                pass
            
            load_data(df_clean)
        
        print()
        print("=" * 70)
        print("ПРОЦЕСС ETL УСПЕШНО ЗАВЕРШЁН!")
        print("=" * 70)
        
        # Вывод информации о БД (если настроена)
        if os.getenv('DB_HOST'):
            print()
            print("Конфигурация БД:")
            print(f"  Хост: {os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}")
            print(f"  База данных: {os.getenv('DB_NAME')}")
            print(f"  Пользователь: {os.getenv('DB_USER')}")
        
    except Exception as e:
        print()
        print("=" * 70)
        print(f"ОШИБКА: {e}")
        print("=" * 70)
        
        if args.verbose:
            import traceback
            print()
            print("Подробная информация об ошибке:")
            traceback.print_exc()
        
        sys.exit(1)


if __name__ == "__main__":
    main()

