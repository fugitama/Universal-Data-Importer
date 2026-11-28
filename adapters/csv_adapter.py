"""Адаптер для читання товарів із CSV-файлу."""

import csv
from typing import Any

from adapters.base import DataAdapter


class CSVAdapter(DataAdapter):
    """Читає дані про товари з CSV-файлу."""

    def __init__(self, file_path: str) -> None:
        """Ініціалізувати адаптер.

        Args:
            file_path: Шлях до CSV-файлу.
        """
        self.file_path = file_path

    def read(self) -> list[dict[str, Any]]:
        """Прочитати товари з файлу.

        Returns:
            Список словників з ключами id, name, price, category.

        Raises:
            FileNotFoundError: Якщо файл не знайдено.
            KeyError: Якщо у файлі бракує потрібної колонки.
            ValueError: Якщо id або price не є числом.
        """
        with open(
            self.file_path,
            "r",
            encoding="utf-8",
            newline=""
        ) as file:
            reader = csv.DictReader(file)
            products = [
                {
                    "id": int(row["id"]),
                    "name": row["name"],
                    "price": float(row["price"]),
                    "category": row["category"]
                }
                for row in reader
            ]
            return products
