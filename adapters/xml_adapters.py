"""Адаптер для читання товарів із XML-файлу."""

import xml.etree.ElementTree as ET
from typing import Any

from adapters.base import DataAdapter


class XMLAdapter(DataAdapter):
    """Читає дані про товари з XML-файлу."""

    def __init__(self, file_path: str) -> None:
        """Ініціалізувати адаптер.

        Args:
            file_path: Шлях до XML-файлу.
        """
        self.file_path = file_path

    def read(self) -> list[dict[str, Any]]:
        """Прочитати товари з елементів product.

        Ідентифікатор може бути атрибутом або вкладеним тегом id.

        Returns:
            Список словників з ключами id, name, price, category.

        Raises:
            FileNotFoundError: Якщо файл не знайдено.
            xml.etree.ElementTree.ParseError: Якщо XML некоректний.
            TypeError: Якщо бракує id або price.
            ValueError: Якщо id або price не є числом.
        """
        root = ET.parse(self.file_path).getroot()
        products = []

        for product in root.findall("product"):
            products.append({
                "id": int(product.get("id") or product.findtext("id")),
                "name": product.findtext("name"),
                "price": int|float(product.findtext("price")),
                "category": product.findtext("category")
            })

        return products
