"""Аналіз цін товарів."""

from models.product import Product


class DataAnalyzer:
    """Обчислює показники для списку товарів."""

    def __init__(self, products: list[Product]) -> None:
        """Ініціалізувати аналізатор.

        Args:
            products: Товари для аналізу.
        """
        self.products = products

    def calculate_total_price(self) -> float:
        """Обчислити загальну ціну товарів.

        Returns:
            Сума цін або 0, якщо список порожній.
        """
        return sum(product.price for product in self.products)

    def calculate_average_price(self) -> float:
        """Обчислити середню ціну товарів.

        Returns:
            Середня ціна або 0, якщо список порожній.
        """
        if not self.products:
            return 0

        return self.calculate_total_price() / len(self.products)
