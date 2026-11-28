"""Адаптер для читання товарів із JSON-файлу."""

import json
from typing import Any

from adapters.base import DataAdapter


class JSONAdapter(DataAdapter):
    """Читає дані про товари з JSON-файлу."""

    def __init__(self, file_path: str) -> None:
        """Ініціалізувати адаптер.

        Args:
            file_path: Шлях до JSON-файлу.
        """
        self.file_path = file_path

    def read(self) -> list[dict[str, Any]]:
        """Прочитати товари зі списку під ключем products.

        Returns:
            Список словників з ключами id, name, price, category.

        Raises:
            FileNotFoundError: Якщо файл не знайдено.
            KeyError: Якщо бракує потрібного ключа.
            ValueError: Якщо JSON некоректний або id чи price не є числом.
        """
        with open(self.file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
            products = [
                {
                    "id": int(product["id"]),
                    "name": product["name"],
                    "price": float(product["price"]),
                    "category": product["category"]
                }
                for product in data["products"]
            ]
            return products
