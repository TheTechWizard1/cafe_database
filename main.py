"""
Основное приложение для управления базой данных кафе
"""

import os
import sys
from datetime import datetime

# Добавляем путь к библиотеке
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from lib.database import db
from lib.models import Employee, Table, MenuItem, Order


class CafeManagementSystem:
    """Система управления кафе"""

    def __init__(self):
        self.db = db

    def display_menu(self):
        """Отображение главного меню"""
        while True:
            print("\n" + "=" * 50)
            print("СИСТЕМА УПРАВЛЕНИЯ КАФЕ")
            print("=" * 50)
            print("1. Управление сотрудниками")
            print("2. Управление столиками")
            print("3. Управление меню")
            print("4. Управление заказами")
            print("5. Просмотр отчетов")
            print("6. Поиск информации")
            print("0. Выход")
            print("=" * 50)

            choice = input("Выберите действие: ")

            if choice == "1":
                self.manage_employees()
            elif choice == "2":
                self.manage_tables()
            elif choice == "3":
                self.manage_menu()
            elif choice == "4":
                self.manage_orders()
            elif choice == "5":
                self.view_reports()
            elif choice == "6":
                self.search_info()
            elif choice == "0":
                print("Выход из системы...")
                break
            else:
                print("Неверный выбор. Попробуйте снова.")

    def manage_employees(self):
        """Управление сотрудниками"""
        while True:
            print("\n" + "-" * 30)
            print("УПРАВЛЕНИЕ СОТРУДНИКАМИ")
            print("-" * 30)
            print("1. Показать всех сотрудников")
            print("2. Добавить сотрудника")
            print("3. Найти сотрудника")
            print("4. Обновить информацию")
            print("5. Удалить сотрудника")
            print("0. Назад")

            choice = input("Выберите действие: ")

            if choice == "1":
                self.show_all_employees()
            elif choice == "2":
                self.add_employee()
            elif choice == "3":
                self.find_employee()
            elif choice == "4":
                self.update_employee()
            elif choice == "5":
                self.delete_employee()
            elif choice == "0":
                break

    def show_all_employees(self):
        """Показать всех сотрудников"""
        query = """
        SELECT e.*, 
               COUNT(o.id) as total_orders,
               COALESCE(SUM(o.total_amount), 0) as total_sales
        FROM employees e
        LEFT JOIN orders o ON e.id = o.employee_id
        GROUP BY e.id
        ORDER BY e.full_name
        """

        employees = self.db.fetch_all(query)

        if not employees:
            print("Сотрудники не найдены.")
            return

        print("\nСписок сотрудников:")
        print("-" * 80)
        print(f"{'ID':<4} {'ФИО':<25} {'Должность':<15} {'Телефон':<12} {'Заказов':<8} {'Продажи':<10}")
        print("-" * 80)

        for emp in employees:
            print(f"{emp['id']:<4} {emp['full_name']:<25} {emp['position']:<15} "
                  f"{emp['phone']:<12} {emp['total_orders']:<8} {emp['total_sales']:<10.2f}")

    def add_employee(self):
        """Добавить нового сотрудника"""
        print("\nДобавление нового сотрудника")
        print("-" * 30)

        full_name = input("ФИО: ")
        position = input("Должность (Официант/Повар/Бармен/Администратор): ")
        phone = input("Телефон: ")
        hire_date = input("Дата приема (ГГГГ-ММ-ДД) [сегодня]: ") or datetime.now().strftime("%Y-%m-%d")
        salary = float(input("Зарплата: "))

        query = """
        INSERT INTO employees (full_name, position, phone, hire_date, salary)
        VALUES (?, ?, ?, ?, ?)
        """

        try:
            self.db.execute_query(query, (full_name, position, phone, hire_date, salary))
            print("Сотрудник успешно добавлен!")
        except Exception as e:
            print(f"Ошибка при добавлении сотрудника: {e}")

    def find_employee(self):
        """Найти сотрудника"""
        search_term = input("Введите ФИО или часть ФИО для поиска: ")

        query = """
        SELECT * FROM employees 
        WHERE full_name LIKE ?
        ORDER BY full_name
        """

        employees = self.db.fetch_all(query, (f"%{search_term}%",))

        if not employees:
            print("Сотрудники не найдены.")
            return

        print(f"\nНайдено {len(employees)} сотрудников:")
        print("-" * 60)
        for emp in employees:
            print(f"ID: {emp['id']}, ФИО: {emp['full_name']}, Должность: {emp['position']}, "
                  f"Телефон: {emp['phone']}")

    def update_employee(self):
        """Обновить информацию о сотруднике"""
        try:
            emp_id = int(input("Введите ID сотрудника для обновления: "))

            # Проверить существование сотрудника
            emp = self.db.fetch_one("SELECT * FROM employees WHERE id = ?", (emp_id,))
            if not emp:
                print("Сотрудник не найден!")
                return

            print(f"\nТекущая информация о сотруднике {emp['full_name']}:")
            print(f"Должность: {emp['position']}")
            print(f"Телефон: {emp['phone']}")
            print(f"Дата приема: {emp['hire_date']}")
            print(f"Зарплата: {emp['salary']}")
            print("-" * 40)

            position = input(f"Новая должность [{emp['position']}]: ") or emp['position']
            phone = input(f"Новый телефон [{emp['phone']}]: ") or emp['phone']
            hire_date = input(f"Новая дата приема [{emp['hire_date']}]: ") or emp['hire_date']

            try:
                salary_input = input(f"Новая зарплата [{emp['salary']}]: ")
                salary = float(salary_input) if salary_input else emp['salary']
            except ValueError:
                print("Ошибка: введите корректную зарплату")
                return

            query = """
            UPDATE employees 
            SET position = ?, phone = ?, hire_date = ?, salary = ?
            WHERE id = ?
            """

            self.db.execute_query(query, (position, phone, hire_date, salary, emp_id))
            print("Информация о сотруднике успешно обновлена!")

        except ValueError:
            print("Ошибка: введите корректный ID")

    def delete_employee(self):
        """Удалить сотрудника"""
        try:
            emp_id = int(input("Введите ID сотрудника для удаления: "))

            # Проверить, есть ли у сотрудника заказы
            orders = self.db.fetch_one(
                "SELECT COUNT(*) as count FROM orders WHERE employee_id = ?",
                (emp_id,)
            )

            if orders and orders['count'] > 0:
                confirm = input(f"У сотрудника {orders['count']} заказов. "
                               f"Удалить все связанные записи? (y/n): ")
                if confirm.lower() != 'y':
                    print("Удаление отменено.")
                    return

            # Получить имя для сообщения
            emp = self.db.fetch_one("SELECT full_name FROM employees WHERE id = ?", (emp_id,))

            query = "DELETE FROM employees WHERE id = ?"
            self.db.execute_query(query, (emp_id,))

            if emp:
                print(f"Сотрудник '{emp['full_name']}' удален!")
            else:
                print("Сотрудник удален.")

        except ValueError:
            print("Ошибка: введите корректный ID")

    def manage_tables(self):
        """Управление столиками"""
        while True:
            print("\n" + "-" * 30)
            print("УПРАВЛЕНИЕ СТОЛИКАМИ")
            print("-" * 30)
            print("1. Показать все столики")
            print("2. Добавить столик")
            print("3. Показать свободные столики")
            print("4. Изменить статус столика")
            print("0. Назад")

            choice = input("Выберите действие: ")

            if choice == "1":
                self.show_all_tables()
            elif choice == "2":
                self.add_table()
            elif choice == "3":
                self.show_available_tables()
            elif choice == "4":
                self.change_table_status()
            elif choice == "0":
                break

    def show_all_tables(self):
        """Показать все столики"""
        query = """
        SELECT t.*, 
               COUNT(o.id) as today_orders,
               COALESCE(SUM(o.total_amount), 0) as today_revenue
        FROM tables t
        LEFT JOIN orders o ON t.id = o.table_id 
            AND DATE(o.order_date) = DATE('now')
        GROUP BY t.id
        ORDER BY t.table_number
        """

        tables = self.db.fetch_all(query)

        if not tables:
            print("Столики не найдены.")
            return

        print("\nСписок столиков:")
        print("-" * 70)
        print(f"{'№':<4} {'Номер':<6} {'Вместимость':<12} {'Зал':<15} {'Статус':<10} {'Заказов сегодня':<15}")
        print("-" * 70)

        for table in tables:
            status = "Свободен" if table['is_available'] else "Занят"
            print(f"{table['id']:<4} {table['table_number']:<6} {table['capacity']:<12} "
                  f"{table['location']:<15} {status:<10} {table['today_orders']:<15}")

    def add_table(self):
        """Добавить новый столик"""
        print("\nДобавление нового столика")
        print("-" * 30)

        try:
            table_number = int(input("Номер столика: "))
            capacity = int(input("Вместимость (количество персон): "))
            location = input("Расположение (Основной зал/Терраса/VIP зал/Барная стойка): ")
            is_available = input("Свободен? (y/n): ").lower() == 'y'

            query = """
            INSERT INTO tables (table_number, capacity, location, is_available)
            VALUES (?, ?, ?, ?)
            """

            self.db.execute_query(query, (table_number, capacity, location, is_available))
            print("Столик успешно добавлен!")

        except ValueError:
            print("Ошибка: введите корректные числовые значения")

    def show_available_tables(self):
        """Показать свободные столики"""
        query = """
        SELECT * FROM tables 
        WHERE is_available = 1
        ORDER BY location, table_number
        """

        tables = self.db.fetch_all(query)

        if not tables:
            print("Свободных столиков нет.")
            return

        print("\nСвободные столики:")
        print("-" * 60)
        print(f"{'ID':<4} {'Номер':<6} {'Вместимость':<12} {'Зал':<15}")
        print("-" * 60)

        for table in tables:
            print(f"{table['id']:<4} {table['table_number']:<6} {table['capacity']:<12} {table['location']:<15}")

    def change_table_status(self):
        """Изменить статус столика"""
        try:
            table_id = int(input("ID столика: "))
            new_status = int(input("Статус (1 - свободен, 0 - занят): "))

            query = "UPDATE tables SET is_available = ? WHERE id = ?"
            self.db.execute_query(query, (new_status, table_id))

            status_text = "свободен" if new_status else "занят"
            print(f"Статус столика #{table_id} изменен на '{status_text}'")

        except ValueError:
            print("Ошибка: введите корректные данные")

    def manage_menu(self):
        """Управление меню"""
        while True:
            print("\n" + "-" * 30)
            print("УПРАВЛЕНИЕ МЕНЮ")
            print("-" * 30)
            print("1. Показать все позиции меню")
            print("2. Показать меню по категориям")
            print("3. Добавить позицию в меню")
            print("4. Обновить информацию о позиции")
            print("5. Изменить доступность позиции")
            print("6. Удалить позицию из меню")
            print("0. Назад")

            choice = input("Выберите действие: ")

            if choice == "1":
                self.show_all_menu_items()
            elif choice == "2":
                self.show_menu_by_category()
            elif choice == "3":
                self.add_menu_item()
            elif choice == "4":
                self.update_menu_item()
            elif choice == "5":
                self.change_menu_item_availability()
            elif choice == "6":
                self.delete_menu_item()
            elif choice == "0":
                break

    def show_all_menu_items(self):
        """Показать все позиции меню"""
        query = """
        SELECT * FROM menu_items 
        ORDER BY category, name
        """

        items = self.db.fetch_all(query)

        if not items:
            print("Позиции меню не найдены.")
            return

        print("\nПозиции меню:")
        print("-" * 80)
        print(f"{'ID':<4} {'Название':<20} {'Категория':<15} {'Цена':<10} {'Доступно':<10} {'Описание'}")
        print("-" * 80)

        for item in items:
            available = "Да" if item['is_available'] else "Нет"
            description = item['description'][:30] + "..." if len(item['description']) > 30 else item['description']
            print(f"{item['id']:<4} {item['name']:<20} {item['category']:<15} "
                  f"{item['price']:<10.2f} {available:<10} {description}")

    def show_menu_by_category(self):
        """Показать меню по категориям"""
        categories = self.db.fetch_all("SELECT DISTINCT category FROM menu_items ORDER BY category")

        if not categories:
            print("Категории не найдены.")
            return

        for category in categories:
            category_name = category['category']
            print(f"\n{category_name}:")
            print("-" * 40)

            query = """
            SELECT id, name, price, description 
            FROM menu_items 
            WHERE category = ? AND is_available = 1
            ORDER BY name
            """
            items = self.db.fetch_all(query, (category_name,))

            if items:
                for item in items:
                    print(f"  {item['id']}: {item['name']:<20} - {item['price']:.2f} руб.")
                    if item['description']:
                        print(f"      {item['description']}")
            else:
                print("  (пусто)")

    def add_menu_item(self):
        """Добавить новую позицию в меню"""
        print("\nДобавление новой позиции в меню")
        print("-" * 40)

        name = input("Название: ")

        print("Категории: Напитки, Закуски, Основные блюда, Десерты, Другое")
        category = input("Категория: ")

        try:
            price = float(input("Цена: "))
        except ValueError:
            print("Ошибка: введите корректную цену (число)")
            return

        description = input("Описание (опционально): ")
        is_available = input("Доступно для заказа? (y/n): ").lower() == 'y'

        query = """
        INSERT INTO menu_items (name, category, price, description, is_available)
        VALUES (?, ?, ?, ?, ?)
        """

        try:
            self.db.execute_query(query, (name, category, price, description, is_available))
            print("Позиция успешно добавлена в меню!")
        except Exception as e:
            print(f"Ошибка при добавлении позиции: {e}")

    def update_menu_item(self):
        """Обновить информацию о позиции меню"""
        try:
            item_id = int(input("ID позиции для обновления: "))

            # Проверить существование позиции
            item = self.db.fetch_one("SELECT * FROM menu_items WHERE id = ?", (item_id,))
            if not item:
                print("Позиция не найдена!")
                return

            print(f"\nТекущая информация:")
            print(f"Название: {item['name']}")
            print(f"Категория: {item['category']}")
            print(f"Цена: {item['price']}")
            print(f"Описание: {item['description']}")
            print(f"Доступно: {'Да' if item['is_available'] else 'Нет'}")
            print("-" * 40)

            name = input(f"Новое название [{item['name']}]: ") or item['name']
            category = input(f"Новая категория [{item['category']}]: ") or item['category']

            try:
                price_input = input(f"Новая цена [{item['price']}]: ")
                price = float(price_input) if price_input else item['price']
            except ValueError:
                print("Ошибка: введите корректную цену")
                return

            description = input(f"Новое описание [{item['description']}]: ") or item['description']

            available_input = input(f"Доступно? (y/n) [{'y' if item['is_available'] else 'n'}]: ")
            is_available = available_input.lower() == 'y' if available_input else item['is_available']

            query = """
            UPDATE menu_items 
            SET name = ?, category = ?, price = ?, description = ?, is_available = ?
            WHERE id = ?
            """

            self.db.execute_query(query, (name, category, price, description, is_available, item_id))
            print("Информация о позиции успешно обновлена!")

        except ValueError:
            print("Ошибка: введите корректный ID (число)")
        except Exception as e:
            print(f"Ошибка при обновлении позиции: {e}")

    def change_menu_item_availability(self):
        """Изменить доступность позиции меню"""
        try:
            item_id = int(input("ID позиции: "))

            # Проверить наличие позиции
            item = self.db.fetch_one("SELECT name, is_available FROM menu_items WHERE id = ?", (item_id,))
            if not item:
                print("Позиция не найдена!")
                return

            current_status = "доступна" if item['is_available'] else "недоступна"
            print(f"Позиция '{item['name']}' сейчас {current_status}")

            new_status = input("Сделать доступной? (y/n): ").lower() == 'y'

            query = "UPDATE menu_items SET is_available = ? WHERE id = ?"
            self.db.execute_query(query, (new_status, item_id))

            status_text = "доступна" if new_status else "недоступна"
            print(f"Позиция '{item['name']}' теперь {status_text}")

        except ValueError:
            print("Ошибка: введите корректный ID")

    def delete_menu_item(self):
        """Удалить позицию из меню"""
        try:
            item_id = int(input("ID позиции для удаления: "))

            # Проверить, используется ли позиция в заказах
            usage = self.db.fetch_one(
                "SELECT COUNT(*) as count FROM order_items WHERE menu_item_id = ?",
                (item_id,)
            )

            if usage and usage['count'] > 0:
                confirm = input(f"Эта позиция используется в {usage['count']} заказах. "
                               f"Удалить все связанные записи? (y/n): ")
                if confirm.lower() != 'y':
                    print("Удаление отменено.")
                    return

            # Получить название для сообщения
            item = self.db.fetch_one("SELECT name FROM menu_items WHERE id = ?", (item_id,))

            query = "DELETE FROM menu_items WHERE id = ?"
            self.db.execute_query(query, (item_id,))

            if item:
                print(f"Позиция '{item['name']}' удалена из меню!")
            else:
                print("Позиция удалена.")

        except ValueError:
            print("Ошибка: введите корректный ID")

    def manage_orders(self):
        """Управление заказами"""
        while True:
            print("\n" + "-" * 30)
            print("УПРАВЛЕНИЕ ЗАКАЗАМИ")
            print("-" * 30)
            print("1. Создать новый заказ")
            print("2. Показать активные заказы")
            print("3. Показать все заказы за период")
            print("4. Изменить статус заказа")
            print("5. Добавить позицию в заказ")
            print("0. Назад")

            choice = input("Выберите действие: ")

            if choice == "1":
                self.create_order()
            elif choice == "2":
                self.show_active_orders()
            elif choice == "3":
                self.show_orders_by_period()
            elif choice == "4":
                self.change_order_status()
            elif choice == "5":
                self.add_order_item()
            elif choice == "0":
                break

    def create_order(self):
        """Создать новый заказ"""
        print("\nСоздание нового заказ")
        print("-" * 30)

        # Показать свободные столики
        self.show_available_tables()

        try:
            table_id = int(input("\nID столика: "))

            # Проверить доступность столика
            table = self.db.fetch_one("SELECT is_available FROM tables WHERE id = ?", (table_id,))
            if not table or not table['is_available']:
                print("Столик не найден или занят!")
                return

            # Показать официантов
            waiters = self.db.fetch_all("SELECT id, full_name FROM employees WHERE position = 'Официант'")
            print("\nДоступные официанты:")
            for waiter in waiters:
                print(f"{waiter['id']}: {waiter['full_name']}")

            employee_id = int(input("\nID официанта: "))

            # Создать заказ
            order_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            query = """
            INSERT INTO orders (table_id, employee_id, order_date, status, total_amount)
            VALUES (?, ?, ?, ?, 0)
            """
            cursor = self.db.execute_query(query, (table_id, employee_id, order_date, "Новый"))
            order_id = cursor.lastrowid

            # Обновить статус столика
            self.db.execute_query("UPDATE tables SET is_available = 0 WHERE id = ?", (table_id,))

            print(f"\nЗаказ #{order_id} создан успешно!")
            print("Теперь добавьте позиции в заказ.")

            # Добавление позиций
            self.add_items_to_order(order_id)

        except ValueError:
            print("Ошибка: введите корректный ID (число)")
        except Exception as e:
            print(f"Ошибка при создании заказа: {e}")

    def add_items_to_order(self, order_id: int):
        """Добавить позиции в заказ"""
        while True:
            print("\nДобавление позиций в заказ")
            print("-" * 30)

            # Показать меню
            menu_items = self.db.fetch_all("""
                SELECT id, name, price, category 
                FROM menu_items 
                WHERE is_available = 1
                ORDER BY category, name
            """)

            print("\nДоступные позиции меню:")
            print("-" * 60)
            print(f"{'ID':<4} {'Название':<20} {'Категория':<15} {'Цена':<10}")
            print("-" * 60)

            for item in menu_items:
                print(f"{item['id']:<4} {item['name']:<20} {item['category']:<15} {item['price']:<10.2f}")

            try:
                menu_item_id = int(input("\nID позиции меню (0 - закончить): "))

                if menu_item_id == 0:
                    break

                quantity = int(input("Количество: "))

                # Получить цену позиции
                item = self.db.fetch_one("SELECT price FROM menu_items WHERE id = ?", (menu_item_id,))
                if not item:
                    print("Позиция не найдена!")
                    continue

                price = item['price'] * quantity
                notes = input("Примечания (опционально): ")

                # Добавить позицию в заказ
                query = """
                INSERT INTO order_items (order_id, menu_item_id, quantity, price, notes)
                VALUES (?, ?, ?, ?, ?)
                """
                self.db.execute_query(query, (order_id, menu_item_id, quantity, price, notes))

                # Обновить общую сумму заказа
                self.update_order_total(order_id)

                print("Позиция добавлена в заказ!")

            except ValueError:
                print("Ошибка: введите корректное число")

    def update_order_total(self, order_id: int):
        """Обновить общую сумму заказа"""
        query = """
        UPDATE orders 
        SET total_amount = (
            SELECT COALESCE(SUM(price), 0) 
            FROM order_items 
            WHERE order_id = ?
        )
        WHERE id = ?
        """
        self.db.execute_query(query, (order_id, order_id))

    def show_active_orders(self):
        """Показать активные заказы"""
        query = """
        SELECT o.*, 
               t.table_number,
               e.full_name as employee_name,
               COUNT(oi.id) as items_count
        FROM orders o
        JOIN tables t ON o.table_id = t.id
        JOIN employees e ON o.employee_id = e.id
        LEFT JOIN order_items oi ON o.id = oi.order_id
        WHERE o.status NOT IN ('Оплачен', 'Отменен')
        GROUP BY o.id
        ORDER BY o.order_date DESC
        """

        orders = self.db.fetch_all(query)

        if not orders:
            print("Активных заказов нет.")
            return

        print("\nАктивные заказы:")
        print("-" * 100)
        print(f"{'ID':<4} {'Дата':<20} {'Стол':<6} {'Официант':<20} {'Статус':<15} {'Позиций':<8} {'Сумма':<10}")
        print("-" * 100)

        for order in orders:
            print(f"{order['id']:<4} {order['order_date']:<20} {order['table_number']:<6} "
                  f"{order['employee_name']:<20} {order['status']:<15} "
                  f"{order['items_count']:<8} {order['total_amount']:<10.2f}")

    def show_orders_by_period(self):
        """Показать все заказы за период"""
        start_date = input("Начальная дата (ГГГГ-ММ-ДД): ")
        end_date = input("Конечная дата (ГГГГ-ММ-ДД): ")

        query = """
        SELECT o.*, 
               t.table_number,
               e.full_name as employee_name,
               COUNT(oi.id) as items_count
        FROM orders o
        JOIN tables t ON o.table_id = t.id
        JOIN employees e ON o.employee_id = e.id
        LEFT JOIN order_items oi ON o.id = oi.order_id
        WHERE DATE(o.order_date) BETWEEN ? AND ?
        GROUP BY o.id
        ORDER BY o.order_date DESC
        """

        orders = self.db.fetch_all(query, (start_date, end_date))

        if not orders:
            print(f"Заказы за период {start_date} - {end_date} не найдены.")
            return

        print(f"\nЗаказы за период {start_date} - {end_date}:")
        print("-" * 100)
        print(f"{'ID':<4} {'Дата':<20} {'Стол':<6} {'Официант':<20} {'Статус':<15} {'Позиций':<8} {'Сумма':<10}")
        print("-" * 100)

        total_amount = 0
        for order in orders:
            print(f"{order['id']:<4} {order['order_date']:<20} {order['table_number']:<6} "
                  f"{order['employee_name']:<20} {order['status']:<15} "
                  f"{order['items_count']:<8} {order['total_amount']:<10.2f}")
            total_amount += order['total_amount']

        print(f"\nИтого за период: {len(orders)} заказов на сумму {total_amount:.2f} руб.")

    def change_order_status(self):
        """Изменить статус заказа"""
        try:
            order_id = int(input("ID заказа: "))
            print("Доступные статусы: Новый, Готовится, Готов, Оплачен, Отменен")
            new_status = input("Новый статус: ")

            query = "UPDATE orders SET status = ? WHERE id = ?"
            self.db.execute_query(query, (new_status, order_id))

            # Если заказ оплачен, освободить столик
            if new_status == "Оплачен":
                # Получить ID столика
                order = self.db.fetch_one("SELECT table_id FROM orders WHERE id = ?", (order_id,))
                if order:
                    self.db.execute_query("UPDATE tables SET is_available = 1 WHERE id = ?", (order['table_id'],))
                    print(f"Столик #{order['table_id']} освобожден")

            print(f"Статус заказа #{order_id} изменен на '{new_status}'")

        except ValueError:
            print("Ошибка: введите корректные данные")

    def add_order_item(self):
        """Добавить позицию в существующий заказ"""
        try:
            order_id = int(input("ID заказа: "))

            # Проверить существование заказа
            order = self.db.fetch_one("SELECT id, status FROM orders WHERE id = ?", (order_id,))
            if not order:
                print("Заказ не найден!")
                return

            if order['status'] in ['Оплачен', 'Отменен']:
                print("Нельзя добавлять позиции в оплаченный или отмененный заказ!")
                return

            self.add_items_to_order(order_id)

        except ValueError:
            print("Ошибка: введите корректный ID заказа")

    def view_reports(self):
        """Просмотр отчетов"""
        while True:
            print("\n" + "-" * 30)
            print("ОТЧЕТЫ И СТАТИСТИКА")
            print("-" * 30)
            print("1. Продажи за сегодня")
            print("2. Продажи за период")
            print("3. Самые популярные позиции")
            print("4. Статистика по сотрудникам")
            print("5. Загрузка столиков")
            print("0. Назад")

            choice = input("Выберите отчет: ")

            if choice == "1":
                self.today_sales_report()
            elif choice == "2":
                self.period_sales_report()
            elif choice == "3":
                self.popular_items_report()
            elif choice == "4":
                self.employee_stats_report()
            elif choice == "5":
                self.table_occupancy_report()
            elif choice == "0":
                break

    def today_sales_report(self):
        """Отчет по продажам за сегодня"""
        query = """
        SELECT 
            COUNT(DISTINCT o.id) as orders_count,
            COUNT(oi.id) as items_count,
            COALESCE(SUM(o.total_amount), 0) as total_revenue,
            COALESCE(AVG(o.total_amount), 0) as avg_order_value
        FROM orders o
        LEFT JOIN order_items oi ON o.id = oi.order_id
        WHERE DATE(o.order_date) = DATE('now')
        AND o.status = 'Оплачен'
        """

        result = self.db.fetch_one(query)

        print("\n" + "=" * 50)
        print("ОТЧЕТ ПО ПРОДАЖАМ ЗА СЕГОДНЯ")
        print("=" * 50)
        print(f"Количество заказов: {result['orders_count']}")
        print(f"Количество позиций: {result['items_count']}")
        print(f"Общая выручка: {result['total_revenue']:.2f} руб.")
        print(f"Средний чек: {result['avg_order_value']:.2f} руб.")

        # Детализация по категориям
        query_categories = """
        SELECT 
            mi.category,
            COUNT(oi.id) as items_count,
            SUM(oi.price) as category_revenue
        FROM order_items oi
        JOIN menu_items mi ON oi.menu_item_id = mi.id
        JOIN orders o ON oi.order_id = o.id
        WHERE DATE(o.order_date) = DATE('now')
        AND o.status = 'Оплачен'
        GROUP BY mi.category
        ORDER BY category_revenue DESC
        """

        categories = self.db.fetch_all(query_categories)

        if categories:
            print("\nПродажи по категориям:")
            print("-" * 40)
            for cat in categories:
                print(f"{cat['category']:<15}: {cat['items_count']:<4} шт. | {cat['category_revenue']:.2f} руб.")

    def period_sales_report(self):
        """Отчет по продажам за период"""
        start_date = input("Начальная дата (ГГГГ-ММ-ДД): ")
        end_date = input("Конечная дата (ГГГГ-ММ-ДД): ")

        query = """
        SELECT 
            DATE(o.order_date) as order_date,
            COUNT(DISTINCT o.id) as orders_count,
            COUNT(oi.id) as items_count,
            COALESCE(SUM(o.total_amount), 0) as total_revenue,
            COALESCE(AVG(o.total_amount), 0) as avg_order_value
        FROM orders o
        LEFT JOIN order_items oi ON o.id = oi.order_id
        WHERE DATE(o.order_date) BETWEEN ? AND ?
            AND o.status = 'Оплачен'
        GROUP BY DATE(o.order_date)
        ORDER BY order_date
        """

        results = self.db.fetch_all(query, (start_date, end_date))

        if not results:
            print(f"\nНет данных за период с {start_date} по {end_date}")
            return

        print(f"\n" + "=" * 60)
        print(f"ОТЧЕТ ПО ПРОДАЖАМ ЗА ПЕРИОД: {start_date} - {end_date}")
        print("=" * 60)

        total_orders = 0
        total_items = 0
        total_revenue = 0

        for row in results:
            print(f"\nДата: {row['order_date']}")
            print(f"  Заказов: {row['orders_count']}")
            print(f"  Позиций: {row['items_count']}")
            print(f"  Выручка: {row['total_revenue']:.2f} руб.")
            print(f"  Средний чек: {row['avg_order_value']:.2f} руб.")

            total_orders += row['orders_count']
            total_items += row['items_count']
            total_revenue += row['total_revenue']

        print(f"\n" + "-" * 60)
        print(f"ИТОГО за период:")
        print(f"  Всего заказов: {total_orders}")
        print(f"  Всего позиций: {total_items}")
        print(f"  Общая выручка: {total_revenue:.2f} руб.")
        print(f"  Средний чек за период: {total_revenue / total_orders if total_orders > 0 else 0:.2f} руб.")
        print("=" * 60)

    def popular_items_report(self):
        """Отчет по самым популярным позициям"""
        period = input("За какой период? (день/неделя/месяц/все): ").lower()

        if period == "день":
            date_filter = "AND DATE(o.order_date) = DATE('now')"
        elif period == "неделя":
            date_filter = "AND DATE(o.order_date) >= DATE('now', '-7 days')"
        elif period == "месяц":
            date_filter = "AND DATE(o.order_date) >= DATE('now', '-30 days')"
        else:
            date_filter = ""

        query = f"""
        SELECT 
            mi.name,
            mi.category,
            COUNT(oi.id) as times_ordered,
            SUM(oi.quantity) as total_quantity,
            SUM(oi.price) as total_revenue,
            ROUND(AVG(oi.quantity), 1) as avg_quantity_per_order
        FROM order_items oi
        JOIN menu_items mi ON oi.menu_item_id = mi.id
        JOIN orders o ON oi.order_id = o.id
        WHERE o.status = 'Оплачен'
            {date_filter}
        GROUP BY mi.id
        ORDER BY total_quantity DESC
        LIMIT 10
        """

        results = self.db.fetch_all(query)

        if not results:
            print("Нет данных для отчета.")
            return

        period_text = {
            "день": "за сегодня",
            "неделя": "за неделю",
            "месяц": "за месяц",
            "все": "за всё время"
        }.get(period, "за выбранный период")

        print(f"\n" + "=" * 70)
        print(f"САМЫЕ ПОПУЛЯРНЫЕ ПОЗИЦИИ {period_text.upper()}")
        print("=" * 70)
        print(f"{'Название':<20} {'Категория':<15} {'Заказов':<8} {'Кол-во':<8} {'Выручка':<12} {'Ср.кол-во':<10}")
        print("-" * 70)

        for row in results:
            print(f"{row['name']:<20} {row['category']:<15} {row['times_ordered']:<8} "
                  f"{row['total_quantity']:<8} {row['total_revenue']:<12.2f} "
                  f"{row['avg_quantity_per_order']:<10.1f}")

    def employee_stats_report(self):
        """Отчет по статистике сотрудников"""
        query = """
        SELECT 
            e.id,
            e.full_name,
            e.position,
            e.hire_date,
            COUNT(o.id) as total_orders,
            COALESCE(SUM(o.total_amount), 0) as total_sales,
            COALESCE(AVG(o.total_amount), 0) as avg_order_value,
            COALESCE(MAX(o.total_amount), 0) as max_order_value,
            COALESCE(MIN(o.total_amount), 0) as min_order_value
        FROM employees e
        LEFT JOIN orders o ON e.id = o.employee_id
            AND o.status = 'Оплачен'
            AND DATE(o.order_date) >= DATE('now', '-30 days')
        GROUP BY e.id
        ORDER BY total_sales DESC
        """

        results = self.db.fetch_all(query)

        if not results:
            print("Нет данных о сотрудниках.")
            return

        print("\n" + "=" * 100)
        print("СТАТИСТИКА СОТРУДНИКОВ ЗА ПОСЛЕДНИЕ 30 ДНЕЙ")
        print("=" * 100)
        print(f"{'ФИО':<25} {'Должность':<15} {'Заказов':<8} {'Выручка':<12} "
              f"{'Ср.чек':<10} {'Макс.чек':<10} {'Мин.чек':<10}")
        print("-" * 100)

        for row in results:
            print(f"{row['full_name']:<25} {row['position']:<15} {row['total_orders']:<8} "
                  f"{row['total_sales']:<12.2f} {row['avg_order_value']:<10.2f} "
                  f"{row['max_order_value']:<10.2f} {row['min_order_value']:<10.2f}")

        # Дополнительная статистика
        print("\n" + "-" * 50)
        print("ДОПОЛНИТЕЛЬНАЯ СТАТИСТИКА:")

        # Лучший сотрудник по выручке
        best_employee = max(results, key=lambda x: x['total_sales']) if results else None
        if best_employee and best_employee['total_sales'] > 0:
            print(f"Лучший сотрудник по выручке: {best_employee['full_name']} "
                  f"({best_employee['total_sales']:.2f} руб.)")

        # Средняя выручка на сотрудника
        avg_sales = sum(row['total_sales'] for row in results) / len(results) if results else 0
        print(f"Средняя выручка на сотрудника: {avg_sales:.2f} руб.")

    def table_occupancy_report(self):
        """Отчет по загрузке столиков"""
        period = input("За какой период? (день/неделя/месяц): ").lower()

        if period == "день":
            date_filter = "AND DATE(o.order_date) = DATE('now')"
            group_by = "DATE(o.order_date), t.location"
        elif period == "неделя":
            date_filter = "AND DATE(o.order_date) >= DATE('now', '-7 days')"
            group_by = "t.location"
        else:  # месяц
            date_filter = "AND DATE(o.order_date) >= DATE('now', '-30 days')"
            group_by = "t.location"

        query = f"""
        SELECT 
            t.location,
            COUNT(DISTINCT t.id) as total_tables,
            COUNT(DISTINCT CASE WHEN o.id IS NOT NULL THEN t.id END) as used_tables,
            COUNT(DISTINCT o.id) as total_orders,
            COALESCE(SUM(o.total_amount), 0) as total_revenue,
            ROUND(
                COUNT(DISTINCT CASE WHEN o.id IS NOT NULL THEN t.id END) * 100.0 / 
                COUNT(DISTINCT t.id), 
                1
            ) as occupancy_rate
        FROM tables t
        LEFT JOIN orders o ON t.id = o.table_id
            AND o.status = 'Оплачен'
            {date_filter}
        GROUP BY {group_by}
        ORDER BY occupancy_rate DESC
        """

        results = self.db.fetch_all(query)

        if not results:
            print("Нет данных для отчета.")
            return

        period_text = {"день": "сегодня", "неделя": "за неделю", "месяц": "за месяц"}.get(period, "")

        print(f"\n" + "=" * 80)
        print(f"ЗАГРУЗКА СТОЛИКОВ ПО ЗАЛАМ {period_text.upper()}")
        print("=" * 80)
        print(f"{'Зал':<15} {'Всего':<8} {'Использовано':<12} {'Заказов':<10} "
              f"{'Выручка':<12} {'Загрузка':<10}")
        print("-" * 80)

        total_tables = 0
        total_used = 0
        total_orders = 0
        total_revenue = 0

        for row in results:
            print(f"{row['location']:<15} {row['total_tables']:<8} {row['used_tables']:<12} "
                  f"{row['total_orders']:<10} {row['total_revenue']:<12.2f} "
                  f"{row['occupancy_rate']}%")

            total_tables += row['total_tables']
            total_used += row['used_tables']
            total_orders += row['total_orders']
            total_revenue += row['total_revenue']

        if total_tables > 0:
            overall_occupancy = (total_used / total_tables) * 100
            print(f"\n" + "-" * 80)
            print(f"ИТОГО: {total_used}/{total_tables} столиков использовано "
                  f"({overall_occupancy:.1f}% загрузки)")
            print(f"Всего заказов: {total_orders}")
            print(f"Общая выручка: {total_revenue:.2f} руб.")
            print(f"Средняя выручка на столик: {total_revenue / total_used if total_used > 0 else 0:.2f} руб.")

    def search_info(self):
        """Поиск информации"""
        while True:
            print("\n" + "-" * 30)
            print("ПОИСК ИНФОРМАЦИИ")
            print("-" * 30)
            print("1. Поиск заказа по номеру")
            print("2. Поиск по клиенту (если добавим таблицу клиентов)")
            print("3. Поиск по сотруднику")
            print("4. Поиск по дате")
            print("0. Назад")

            choice = input("Выберите тип поиска: ")

            if choice == "1":
                self.search_order_by_id()
            elif choice == "2":
                print("Функционал будет добавлен позже")
            elif choice == "3":
                self.search_by_employee()
            elif choice == "4":
                self.search_by_date()
            elif choice == "0":
                break

    def search_order_by_id(self):
        """Поиск заказа по ID"""
        try:
            order_id = int(input("Введите номер заказа: "))

            query = """
            SELECT 
                o.*,
                t.table_number,
                e.full_name as employee_name,
                GROUP_CONCAT(mi.name || ' x' || oi.quantity, ', ') as items
            FROM orders o
            JOIN tables t ON o.table_id = t.id
            JOIN employees e ON o.employee_id = e.id
            LEFT JOIN order_items oi ON o.id = oi.order_id
            LEFT JOIN menu_items mi ON oi.menu_item_id = mi.id
            WHERE o.id = ?
            GROUP BY o.id
            """

            order = self.db.fetch_one(query, (order_id,))

            if not order:
                print("Заказ не найден.")
                return

            print("\n" + "=" * 60)
            print(f"ЗАКАЗ #{order['id']}")
            print("=" * 60)
            print(f"Дата: {order['order_date']}")
            print(f"Стол: {order['table_number']}")
            print(f"Официант: {order['employee_name']}")
            print(f"Статус: {order['status']}")
            print(f"Сумма: {order['total_amount']:.2f} руб.")
            print(f"Позиции: {order['items']}")
            print("=" * 60)

        except ValueError:
            print("Ошибка: введите корректный номер заказа")

    def search_by_employee(self):
        """Поиск по сотруднику"""
        search_term = input("Введите ФИО сотрудника или часть: ")

        query = """
        SELECT 
            e.*,
            COUNT(o.id) as total_orders,
            COALESCE(SUM(o.total_amount), 0) as total_sales
        FROM employees e
        LEFT JOIN orders o ON e.id = o.employee_id
        WHERE e.full_name LIKE ?
        GROUP BY e.id
        ORDER BY e.full_name
        """

        results = self.db.fetch_all(query, (f"%{search_term}%",))

        if not results:
            print("Сотрудники не найдены.")
            return

        print(f"\nНайдено {len(results)} сотрудников:")
        print("-" * 80)
        for emp in results:
            print(f"\nID: {emp['id']}")
            print(f"ФИО: {emp['full_name']}")
            print(f"Должность: {emp['position']}")
            print(f"Телефон: {emp['phone']}")
            print(f"Дата приема: {emp['hire_date']}")
            print(f"Зарплата: {emp['salary']:.2f} руб.")
            print(f"Заказов: {emp['total_orders']}")
            print(f"Выручка: {emp['total_sales']:.2f} руб.")
            print("-" * 40)

    def search_by_date(self):
        """Поиск по дате"""
        date = input("Введите дату (ГГГГ-ММ-ДД): ")

        query = """
        SELECT 
            o.*,
            t.table_number,
            e.full_name as employee_name,
            COUNT(oi.id) as items_count,
            GROUP_CONCAT(mi.name || ' x' || oi.quantity, ', ') as items
        FROM orders o
        JOIN tables t ON o.table_id = t.id
        JOIN employees e ON o.employee_id = e.id
        LEFT JOIN order_items oi ON o.id = oi.order_id
        LEFT JOIN menu_items mi ON oi.menu_item_id = mi.id
        WHERE DATE(o.order_date) = ?
        GROUP BY o.id
        ORDER BY o.order_date DESC
        """

        results = self.db.fetch_all(query, (date,))

        if not results:
            print(f"Заказы на дату {date} не найдены.")
            return

        print(f"\nЗаказы на {date}:")
        print("=" * 80)
        print(f"Найдено {len(results)} заказов:")

        total_amount = 0
        for order in results:
            print(f"\nЗаказ #{order['id']}")
            print(f"  Стол: {order['table_number']}")
            print(f"  Официант: {order['employee_name']}")
            print(f"  Статус: {order['status']}")
            print(f"  Сумма: {order['total_amount']:.2f} руб.")
            print(f"  Позиции: {order['items']}")
            total_amount += order['total_amount']

        print(f"\nИтого на {date}: {len(results)} заказов на сумму {total_amount:.2f} руб.")


def main():
    """Основная функция приложения"""
    print("Загрузка системы управления кафе...")

    # Проверка существования базы данных
    if not os.path.exists("data/cafe.db"):
        print("База данных не найдена.")
        create = input("Создать новую базу данных? (y/n): ").lower()
        if create == 'y':
            from scripts.create_db import main as create_db
            create_db()
            from scripts.populate_data import main as populate_data
            populate_data()
        else:
            print("Для работы системы требуется база данных.")
            return

    # Запуск системы
    system = CafeManagementSystem()
    system.display_menu()


if __name__ == "__main__":
    main()