"""
Примеры SQL-запросов для базы данных кафе
"""

import sys
import os

# Добавляем путь к корню проекта
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lib.database import db


def run_example_queries():
    """Запуск примеров запросов"""

    print("Примеры SQL-запросов для базы данных кафе")
    print("=" * 60)

    # 1. Самые популярные позиции меню
    print("\n1. Самые популярные позиции меню:")
    query1 = """
    SELECT 
        mi.name,
        mi.category,
        COUNT(oi.id) as times_ordered,
        SUM(oi.quantity) as total_quantity,
        SUM(oi.price) as total_revenue
    FROM order_items oi
    JOIN menu_items mi ON oi.menu_item_id = mi.id
    GROUP BY mi.id
    ORDER BY total_quantity DESC
    LIMIT 10
    """

    results1 = db.fetch_all(query1)
    for row in results1:
        print(f"{row['name']:<20} | {row['category']:<15} | "
              f"{row['times_ordered']:<4} заказов | "
              f"{row['total_quantity']:<3} шт. | {row['total_revenue']:.2f} руб.")

    # 2. Самые эффективные официанты
    print("\n\n2. Самые эффективные официанты (по выручке):")
    query2 = """
    SELECT 
        e.full_name,
        COUNT(o.id) as orders_count,
        COALESCE(SUM(o.total_amount), 0) as total_sales,
        COALESCE(AVG(o.total_amount), 0) as avg_order_value
    FROM employees e
    LEFT JOIN orders o ON e.id = o.employee_id
    WHERE e.position = 'Официант'
    GROUP BY e.id
    ORDER BY total_sales DESC
    """

    results2 = db.fetch_all(query2)
    for row in results2:
        print(f"{row['full_name']:<25} | {row['orders_count']:<4} заказов | "
              f"{row['total_sales']:<10.2f} руб. | "
              f"Средний чек: {row['avg_order_value']:.2f} руб.")

    # 3. Загрузка столиков по залам
    print("\n\n3. Загрузка столиков по залам (за сегодня):")
    query3 = """
    SELECT 
        t.location,
        COUNT(DISTINCT t.id) as total_tables,
        SUM(CASE WHEN t.is_available = 0 THEN 1 ELSE 0 END) as busy_tables,
        ROUND(
            SUM(CASE WHEN t.is_available = 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(DISTINCT t.id), 
            1
        ) as occupancy_rate
    FROM tables t
    GROUP BY t.location
    ORDER BY occupancy_rate DESC
    """

    results3 = db.fetch_all(query3)
    for row in results3:
        print(f"{row['location']:<15} | {row['busy_tables']}/{row['total_tables']} | "
              f"{row['occupancy_rate']}% занято")

    # 4. Ежедневная выручка за последние 7 дней
    print("\n\n4. Ежедневная выручка за последние 7 дней:")
    query4 = """
    SELECT 
        DATE(o.order_date) as order_date,
        COUNT(DISTINCT o.id) as orders_count,
        COALESCE(SUM(o.total_amount), 0) as daily_revenue
    FROM orders o
    WHERE o.status = 'Оплачен'
        AND DATE(o.order_date) >= DATE('now', '-7 days')
    GROUP BY DATE(o.order_date)
    ORDER BY order_date DESC
    """

    results4 = db.fetch_all(query4)
    for row in results4:
        print(f"{row['order_date']:<12} | {row['orders_count']:<4} заказов | "
              f"{row['daily_revenue']:.2f} руб.")

    # 5. Среднее время обслуживания столика
    print("\n\n5. Средняя сумма заказа по категориям столиков:")
    query5 = """
    SELECT 
        t.location,
        t.capacity,
        COUNT(o.id) as orders_count,
        COALESCE(AVG(o.total_amount), 0) as avg_order_amount
    FROM tables t
    LEFT JOIN orders o ON t.id = o.table_id
        AND o.status = 'Оплачен'
        AND DATE(o.order_date) >= DATE('now', '-30 days')
    GROUP BY t.location, t.capacity
    ORDER BY t.location, t.capacity
    """

    results5 = db.fetch_all(query5)
    for row in results5:
        print(f"{row['location']:<15} | {row['capacity']:<2} персон | "
              f"{row['orders_count']:<4} заказов | "
              f"Средний чек: {row['avg_order_amount']:.2f} руб.")

    # 6. Пиковые часы работы
    print("\n\n6. Пиковые часы работы (количество заказов по часам):")
    query6 = """
    SELECT 
        STRFTIME('%H:00', o.order_date) as hour,
        COUNT(o.id) as orders_count
    FROM orders o
    WHERE DATE(o.order_date) >= DATE('now', '-30 days')
    GROUP BY STRFTIME('%H', o.order_date)
    ORDER BY orders_count DESC
    LIMIT 5
    """

    results6 = db.fetch_all(query6)
    for row in results6:
        print(f"Часы {row['hour']}: {row['orders_count']} заказов")

    print("\n" + "=" * 60)
    print("Примеры запросов завершены!")


if __name__ == "__main__":
    run_example_queries()