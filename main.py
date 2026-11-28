"""Точка входу: імпортує товари з CSV та виводить результати аналізу."""

from adapters import CSVAdapter
from adapters import JSONAdapter
from adapters import XMLAdapter
from services import DataImporter, DataAnalyzer, DataExporter


def main() -> None:
    """Імпортувати товари та вивести середню й загальну ціну."""
    importer = DataImporter()
    products = importer.import_data(JSONAdapter("data/products.json"))

    products_analyzer = DataAnalyzer(products)
    print(products_analyzer.calculate_average_price())
    print(products_analyzer.calculate_total_price())


if __name__ == "__main__":
    main()
