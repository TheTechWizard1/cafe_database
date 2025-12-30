"""
Модуль для работы с базой данных SQLite
"""

import sqlite3
import os
from typing import List, Tuple, Any, Optional
from datetime import datetime


class Database:
    """Класс для работы с базой данных кафе"""

    def __init__(self, db_path: str = "data/cafe.db"):
        """
        Инициализация базы данных

        Args:
            db_path: Путь к файлу базы данных
        """
        self.db_path = db_path
        self.connection = None
        self._ensure_data_directory()

    def _ensure_data_directory(self):
        """Создание директории data, если её нет"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

    def connect(self):
        """Подключение к базе данных"""
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row  # Для доступа к колонкам по имени
        return self.connection

    def disconnect(self):
        """Отключение от базы данных"""
        if self.connection:
            self.connection.close()

    def execute_query(self, query: str, params: Tuple = ()) -> sqlite3.Cursor:
        """
        Выполнение SQL-запроса

        Args:
            query: SQL-запрос
            params: Параметры запроса

        Returns:
            Курсор с результатами
        """
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        return cursor

    def fetch_all(self, query: str, params: Tuple = ()) -> List[sqlite3.Row]:
        """
        Получение всех результатов запроса

        Args:
            query: SQL-запрос
            params: Параметры запроса

        Returns:
            Список строк результата
        """
        cursor = self.execute_query(query, params)
        results = cursor.fetchall()
        cursor.close()
        self.disconnect()
        return results

    def fetch_one(self, query: str, params: Tuple = ()) -> Optional[sqlite3.Row]:
        """
        Получение одной строки результата

        Args:
            query: SQL-запрос
            params: Параметры запроса

        Returns:
            Одна строка результата или None
        """
        cursor = self.execute_query(query, params)
        result = cursor.fetchone()
        cursor.close()
        self.disconnect()
        return result

    def create_tables(self):
        """Создание всех таблиц базы данных"""

        queries = [
            # Таблица сотрудников
            """
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                position TEXT NOT NULL,
                phone TEXT,
                hire_date TEXT,
                salary REAL
            )
            """,

            # Таблица столиков
            """
            CREATE TABLE IF NOT EXISTS tables (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                table_number INTEGER UNIQUE NOT NULL,
                capacity INTEGER NOT NULL,
                location TEXT,
                is_available BOOLEAN DEFAULT 1
            )
            """,

            # Таблица меню
            """
            CREATE TABLE IF NOT EXISTS menu_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                description TEXT,
                is_available BOOLEAN DEFAULT 1
            )
            """,

            # Таблица заказов
            """
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                table_id INTEGER NOT NULL,
                employee_id INTEGER NOT NULL,
                order_date TEXT NOT NULL,
                status TEXT NOT NULL,
                total_amount REAL DEFAULT 0,
                FOREIGN KEY (table_id) REFERENCES tables(id),
                FOREIGN KEY (employee_id) REFERENCES employees(id)
            )
            """,

            # Таблица позиций заказа
            """
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                menu_item_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 1,
                price REAL NOT NULL,
                notes TEXT,
                FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
                FOREIGN KEY (menu_item_id) REFERENCES menu_items(id)
            )
            """,

            # Таблица оплат
            """
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                payment_date TEXT NOT NULL,
                amount REAL NOT NULL,
                payment_method TEXT NOT NULL,
                status TEXT NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(id)
            )
            """
        ]

        for query in queries:
            self.execute_query(query)

        print("Все таблицы успешно созданы!")

    def drop_tables(self):
        """Удаление всех таблиц (осторожно!)"""
        tables = ['payments', 'order_items', 'orders', 'menu_items', 'tables', 'employees']

        for table in tables:
            try:
                self.execute_query(f"DROP TABLE IF EXISTS {table}")
                print(f"Таблица {table} удалена")
            except Exception as e:
                print(f"Ошибка при удалении таблицы {table}: {e}")

    def get_table_info(self, table_name: str):
        """Получение информации о структуре таблицы"""
        query = f"PRAGMA table_info({table_name})"
        return self.fetch_all(query)


# Синглтон для глобального доступа к БД
db = Database()