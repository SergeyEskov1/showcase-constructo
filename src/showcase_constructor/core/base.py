"""
Базовый класс для ORM моделей.
Вынесен отдельно чтобы избежать циклических импортов при росте числа моделей.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
