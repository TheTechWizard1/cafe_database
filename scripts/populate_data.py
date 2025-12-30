"""
Скрипт для заполнения базы данных тестовыми данными
"""

import sys
import os
from datetime import datetime, timedelta

# Добавляем путь к корню проекта
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lib.database import db


def populate_employees():
    """Заполнение таблицы сотрудников"""
    employees = [
        ("Иванов Иван Иванович", "Официант", "+79001234567", "2023-01-15", 35000),
        ("Петрова Анна Сергеевна", "Официант", "+79007654321", "2023-02-20", 35000),
        ("Сидоров Алексей Петрович", "Повар", "+79005556677", "2022-11-10", 50000),
        ("Кузнецова Мария Владимировна", "Бармен", "+79008889900", "2023-03-05", 40000),
        ("Смирнов Дмитрий Алексеевич", "Администратор", "+79001112233", "2022-09-01", 60000),
    ]

    query = """
    INSERT INTO employees (full_name, position, phone, hire_date, salary)
    VALUES (?, ?, ?, ?, ?)
    """

    for emp in employees:
        db.execute_query(query, emp)

    print(f"Добавлено {len(employees)} сотрудников")


def populate_tables():
    """Заполнение таблицы столиков"""
    tables = [
        (1, 2, "Основной зал", 1),
        (2, 4, "Основной зал", 1),
        (3, 4, "Основной зал", 1),
        (4, 6, "Основной зал", 1),
        (5, 2, "Терраса", 1),
        (6, 4, "Терраса", 0),  # Занят
        (7, 8, "VIP зал", 1),
        (8, 2, "Барная стойка", 1),
    ]

    query = """
    INSERT INTO tables (table_number, capacity, location, is_available)
    VALUES (?, ?, ?, ?)
    """

    for table in tables:
        db.execute_query(query, table)

    print(f"Добавлено {len(tables)} столиков")


def populate_menu_items():
    """Заполнение таблицы меню"""
    menu_items = [
        # Напитки
        ("Эспрессо", "Напитки", 150, "Крепкий черный кофе", 1),
        ("Капучино", "Напитки", 200, "Кофе с молочной пенкой", 1),
        ("Латте", "Напитки", 220, "Кофе с большим количеством молока", 1),
        ("Чай черный", "Напитки", 100, "Классический черный чай", 1),
        ("Чай зеленый", "Напитки", 100, "Ароматный зеленый чай", 1),
        ("Сок апельсиновый", "Напитки", 150, "Свежевыжатый апельсиновый сок", 1),

        # Закуски
        ("Салат Цезарь", "Закуски", 350, "Курица, салат, сухарики, соус Цезарь", 1),
        ("Брускетта с томатами", "Закуски", 250, "Хлеб с томатами и базиликом", 1),
        ("Сырная тарелка", "Закуски", 450, "Ассорти из сыров с орехами", 1),

        # Основные блюда
        ("Стейк из лосося", "Основные блюда", 650, "Лосось на гриле с овощами", 1),
        ("Паста Карбонара", "Основные блюда", 420, "Паста с беконом и сыром", 1),
        ("Бургер классический", "Основные блюда", 380, "Говяжья котлета с овощами", 1),
        ("Пицца Маргарита", "Основные блюда", 500, "Классическая пицца с томатами и моцареллой", 1),

        # Десерты
        ("Тирамису", "Десерты", 280, "Итальянский десерт с кофе", 1),
        ("Чизкейк", "Десерты", 250, "Классический чизкейк", 1),
        ("Мороженое", "Десерты", 150, "Пломбир с топпингом", 1),
    ]

    query = """
    INSERT INTO menu_items (name, category, price, description, is_available)
    VALUES (?, ?, ?, ?, ?)
    """

    for item in menu_items:
        db.execute_query(query, item)

    print(f"Добавлено {len(menu_items)} позиций в меню")


def create_sample_orders():
    """Создание примеров заказов"""
    # Получаем ID столиков и сотрудников
    tables = db.fetch_all("SELECT id FROM tables LIMIT 3")
    employees = db.fetch_all("SELECT id FROM employees WHERE position = 'Официант'")
    menu_items = db.fetch_all("SELECT id, price FROM menu_items LIMIT 5")

    if not tables or not employees or not menu_items:
        print("Недостаточно данных для создания заказов")
        return

    # Создаем несколько заказов за последние 7 дней
    for i in range(5):
        table_id = tables[i % len(tables)]['id']
        employee_id = employees[i % len(employees)]['id']
        order_date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d %H:%M:%S")
        status = "Оплачен" if i < 3 else "Новый"

        # Создаем заказ
        order_query = """
        INSERT INTO orders (table_id, employee_id, order_date, status)
        VALUES (?, ?, ?, ?)
        """
        cursor = db.execute_query(order_query, (table_id, employee_id, order_date, status))
        order_id = cursor.lastrowid

        # Добавляем позиции в заказ
        total_amount = 0
        for j in range(1, 4):  # 3 позиции в каждом заказе
            menu_item = menu_items[(i + j) % len(menu_items)]
            quantity = j
            price = menu_item['price'] * quantity
            total_amount += price

            item_query = """
            INSERT INTO order_items (order_id, menu_item_id, quantity, price)
            VALUES (?, ?, ?, ?)
            """
            db.execute_query(item_query, (order_id, menu_item['id'], quantity, price))

        # Обновляем общую сумму заказа
        db.execute_query("UPDATE orders SET total_amount = ? WHERE id = ?", (total_amount, order_id))

        # Создаем оплату для оплаченных заказов
        if status == "Оплачен":
            payment_query = """
            INSERT INTO payments (order_id, payment_date, amount, payment_method, status)
            VALUES (?, ?, ?, ?, ?)
            """
            payment_date = (datetime.now() - timedelta(days=i, hours=1)).strftime("%Y-%m-%d %H:%M:%S")
            db.execute_query(payment_query, (order_id, payment_date, total_amount, "Карта", "Успешно"))

    print("Создано 5 примеров заказов")


def main():
    """Основная функция заполнения данными"""
    print("=" * 50)
    print("Заполнение базы данных тестовыми данными")
    print("=" * 50)

    # Очистка существующих данных (осторожно!)
    clear = input("Очистить существующие данные? (y/n): ").lower()
    if clear == 'y':
        db.drop_tables()
        db.create_tables()
        print("Таблицы очищены и созданы заново")

    # Заполнение данными
    populate_employees()
    populate_tables()
    populate_menu_items()
    create_sample_orders()

    # Вывод статистики
    print("\n" + "=" * 50)
    print("Статистика базы данных:")

    tables = ['employees', 'tables', 'menu_items', 'orders', 'order_items', 'payments']
    for table in tables:
        count = db.fetch_one(f"SELECT COUNT(*) as count FROM {table}")['count']
        print(f"{table}: {count} записей")

    print("=" * 50)
    print("Заполнение тестовыми данными завершено!")


if __name__ == "__main__":
    main()