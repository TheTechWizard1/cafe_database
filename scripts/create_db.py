"""
Скрипт для создания базы данных и таблиц
"""

import sys
import os

# Добавляем путь к корню проекта для импорта модулей
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lib.database import db


def main():
    """Основная функция создания базы данных"""
    print("=" * 50)
    print("Создание базы данных для кафе")
    print("=" * 50)

    # Создание таблиц
    db.create_tables()

    # Проверка создания таблиц
    tables = ['employees', 'tables', 'menu_items', 'orders', 'order_items', 'payments']

    for table in tables:
        try:
            info = db.get_table_info(table)
            print(f"\nТаблица: {table}")
            print(f"Колонок: {len(info)}")
            for col in info:
                print(f"  - {col['name']} ({col['type']})")
        except Exception as e:
            print(f"Ошибка при проверке таблицы {table}: {e}")

    print("\n" + "=" * 50)
    print("База данных успешно создана!")
    print("Файл базы данных: data/cafe.db")
    print("=" * 50)


if __name__ == "__main__":
    main()