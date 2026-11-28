"""Модель товару."""


class Product:
    """Товар з ідентифікатором, назвою, ціною та категорією."""

    def __init__(self, id: int, name: str, price: float, category: str) -> None:
        """Створити товар.

        Args:
            id: Ідентифікатор товару.
            name: Назва товару.
            price: Ціна товару.
            category: Категорія товару.
        """
        self.product_id = id
        self.name = name
        self.price = price
        self.category = category

    def __repr__(self) -> str:
        """Повернути текстове представлення товару."""
        return (f"Product(id={self.product_id}, name='{self.name}', "
                f"price={self.price}, category='{self.category}')")
