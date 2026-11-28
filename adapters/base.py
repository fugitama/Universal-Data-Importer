"""Базовий інтерфейс адаптерів даних."""

from abc import ABC, abstractmethod
from typing import Any


class DataAdapter(ABC):
    """Абстрактний адаптер для читання даних про товари."""

    @abstractmethod
    def read(self) -> list[dict[str, Any]]:
        """Прочитати товари з джерела даних.

        Returns:
            Список словників з ключами id, name, price, category.
        """
