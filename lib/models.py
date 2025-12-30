"""
Модели данных для базы данных кафе
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Employee:
    """Сотрудник кафе"""
    id: Optional[int] = None
    full_name: str = ""
    position: str = ""  # Официант, бармен, повар, администратор
    phone: str = ""
    hire_date: str = ""
    salary: float = 0.0


@dataclass
class Table:
    """Столик в кафе"""
    id: Optional[int] = None
    table_number: int = 0
    capacity: int = 0  # Вместимость
    location: str = ""  # Зал, терраса, VIP
    is_available: bool = True


@dataclass
class MenuItem:
    """Позиция меню"""
    id: Optional[int] = None
    name: str = ""
    category: str = ""  # Напитки, закуски, основные блюда, десерты
    price: float = 0.0
    description: str = ""
    is_available: bool = True


@dataclass
class Order:
    """Заказ"""
    id: Optional[int] = None
    table_id: int = 0
    employee_id: int = 0
    order_date: str = ""
    status: str = ""  # Новый, готовится, готов, оплачен, отменен
    total_amount: float = 0.0


@dataclass
class OrderItem:
    """Позиция в заказе"""
    id: Optional[int] = None
    order_id: int = 0
    menu_item_id: int = 0
    quantity: int = 1
    price: float = 0.0
    notes: str = ""


@dataclass
class Payment:
    """Оплата"""
    id: Optional[int] = None
    order_id: int = 0
    payment_date: str = ""
    amount: float = 0.0
    payment_method: str = ""  # Наличные, карта, онлайн
    status: str = ""  # Успешно, неудачно, ожидает