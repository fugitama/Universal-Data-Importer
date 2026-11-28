"""Імпорт товарів через адаптери."""

from adapters.base import DataAdapter
from models.product import Product


class DataImporter:
    """Отримує дані через адаптер і створює об'єкти Product."""

    def import_data(self, adapter: DataAdapter) -> list[Product]:
        """Імпортувати товари.

        Args:
            adapter: Адаптер, що читає дані з файлу.

        Returns:
            Список об'єктів Product.
        """
        data = adapter.read()
        return [Product(**item) for item in data]
