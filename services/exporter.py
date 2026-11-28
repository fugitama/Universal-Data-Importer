"""Експорт товарів у формати CSV, JSON та XML."""

import csv
import json
import xml.etree.ElementTree as ET
from typing import Any

from models.product import Product


class DataExporter:
    """Записує список товарів у файли різних форматів."""

    def __init__(self, products: list[Product]) -> None:
        """Ініціалізувати експортер.

        Args:
            products: Товари для експорту.
        """
        self.products = products

    def _to_dicts(self) -> list[dict[str, Any]]:
        """Перетворити товари на словники.

        Returns:
            Список словників з ключами id, name, price, category.
        """
        return [
            {
                "id": product.product_id,
                "name": product.name,
                "price": product.price,
                "category": product.category
            }
            for product in self.products
        ]

    def export_csv(self, file_path: str) -> None:
        """Записати товари у CSV-файл.

        Args:
            file_path: Шлях до файлу результату.
        """
        with open(file_path, "w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(
                file, fieldnames=["id", "name", "price", "category"]
            )
            writer.writeheader()
            writer.writerows(self._to_dicts())

    def export_json(self, file_path: str) -> None:
        """Записати товари у JSON-файл під ключем products.

        Args:
            file_path: Шлях до файлу результату.
        """
        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(
                {"products": self._to_dicts()},
                file,
                ensure_ascii=False,
                indent=4
            )

    def export_xml(self, file_path: str) -> None:
        """Записати товари у XML-файл.

        Args:
            file_path: Шлях до файлу результату.
        """
        root = ET.Element("products")

        for item in self._to_dicts():
            product = ET.SubElement(root, "product")
            for key, value in item.items():
                ET.SubElement(product, key).text = str(value)

        tree = ET.ElementTree(root)
        ET.indent(tree)
        tree.write(file_path, encoding="utf-8", xml_declaration=True)
