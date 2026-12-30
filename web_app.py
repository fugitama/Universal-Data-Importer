"""Локальний вебінтерфейс Universal Data Importer (Python 3.9+)."""

import csv
import io
import json
import math
import tempfile
import xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from adapters import CSVAdapter, JSONAdapter, XMLAdapter
from services import DataImporter, DataExporter, DataAnalyzer

ROOT = Path(__file__).resolve().parent
FORMATS = {"csv": CSVAdapter, "json": JSONAdapter, "xml": XMLAdapter}
FIELDS = ("id", "name", "price", "category")
MAX_BYTES = 1024 * 1024
MAX_REQUEST_BYTES = 6 * MAX_BYTES + 1024


def validate_source(source_format: str, content: str) -> None:
    """Перевірити структуру перед викликом оригінальних адаптерів."""
    if source_format == "csv":
        reader = csv.DictReader(io.StringIO(content, newline=""), strict=True)
        if not reader.fieldnames or not set(FIELDS).issubset(reader.fieldnames):
            raise ValueError("CSV має містити колонки id, name, price, category.")
        if len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError("Назви колонок CSV не мають повторюватися.")
        for row in reader:
            if None in row or any(row[key] is None for key in FIELDS):
                raise ValueError("Некоректна кількість значень у рядку CSV.")
    elif source_format == "json":
        data = json.loads(content)
        if not isinstance(data, dict) or not isinstance(data.get("products"), list):
            raise ValueError('JSON має містити масив під ключем "products".')
        for item in data["products"]:
            if not isinstance(item, dict) or not set(FIELDS).issubset(item):
                raise ValueError("Кожен товар повинен містити id, name, price, category.")
            if isinstance(item["id"], bool) or isinstance(item["price"], bool):
                raise ValueError("ID та ціна мають бути числами.")
            if isinstance(item["id"], float) and not item["id"].is_integer():
                raise ValueError("ID має бути цілим числом.")
    else:
        if "<!DOCTYPE" in content or "<!ENTITY" in content:
            raise ValueError("DTD та XML-сутності не підтримуються.")
        root = ET.fromstring(content)
        if root.tag != "products" or any(child.tag != "product" for child in root):
            raise ValueError("XML має містити кореневий тег products та елементи product.")


def convert_data(source_format: str, target_format: str, content: str) -> dict:
    """Імпортувати через адаптер і експортувати через DataExporter."""
    if source_format not in FORMATS or target_format not in FORMATS:
        raise ValueError("Підтримуються лише CSV, JSON і XML.")
    if not isinstance(content, str) or not content.strip():
        raise ValueError("Введіть дані або завантажте файл.")
    content = content.lstrip("\ufeff")
    if len(content.encode("utf-8")) > MAX_BYTES:
        raise ValueError("Максимальний розмір даних — 1 МіБ.")
    validate_source(source_format, content)
    with tempfile.TemporaryDirectory() as temp_dir:
        source = Path(temp_dir) / f"source.{source_format}"
        target = Path(temp_dir) / f"result.{target_format}"
        with source.open("w", encoding="utf-8", newline="") as source_file:
            source_file.write(content)
        products = DataImporter().import_data(FORMATS[source_format](str(source)))
        for product in products:
            if not isinstance(product.name, str) or not isinstance(product.category, str):
                raise ValueError("Назва та категорія мають бути текстом.")
            if not math.isfinite(product.price):
                raise ValueError("Ціна має бути скінченним числом.")
        analyzer = DataAnalyzer(products)
        total = analyzer.calculate_total_price()
        if not math.isfinite(total):
            raise ValueError("Загальна ціна перевищує допустимий діапазон.")
        getattr(DataExporter(products), f"export_{target_format}")(str(target))
        result = target.read_text(encoding="utf-8")
    return {
        "result": result,
        "count": len(products),
        "total": total,
        "average": analyzer.calculate_average_price(),
    }


class Handler(BaseHTTPRequestHandler):
    def send_bytes(self, body: bytes, status=200, content_type="text/plain; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, payload: dict, status=200):
        self.send_bytes(json.dumps(payload, ensure_ascii=False, allow_nan=False).encode("utf-8"),
                        status, "application/json; charset=utf-8")

    def do_GET(self):
        routes = {
            "/": ("index.html", "text/html; charset=utf-8"),
            "/style.css": ("style.css", "text/css; charset=utf-8"),
            "/app.js": ("app.js", "text/javascript; charset=utf-8"),
        }
        if self.path == "/api/examples":
            self.send_json({fmt: (ROOT / "data" / f"products.{fmt}").read_text(encoding="utf-8")
                            for fmt in FORMATS})
        elif self.path in routes:
            name, content_type = routes[self.path]
            self.send_bytes((ROOT / "web" / name).read_bytes(), content_type=content_type)
        else:
            self.send_bytes(b"Not found", 404)

    def do_POST(self):
        if self.path != "/api/convert":
            self.send_json({"error": "Невідомий маршрут."}, 404)
            return
        if self.headers.get_content_type() != "application/json":
            self.send_json({"error": "Очікується JSON-запит."}, 415)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_REQUEST_BYTES:
                self.send_json({"error": "Некоректний або завеликий запит."}, 413)
                return
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("Некоректний запит.")
            source, target = payload.get("source"), payload.get("target")
            if not isinstance(source, str) or not isinstance(target, str):
                raise ValueError("Оберіть вхідний та вихідний формати.")
            self.send_json(convert_data(source, target, payload.get("content")))
        except (ValueError, KeyError, TypeError, ET.ParseError, csv.Error,
                OverflowError, RecursionError) as error:
            self.send_json({"error": f"Не вдалося конвертувати дані: {error}"}, 400)


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("Universal Data Importer: http://127.0.0.1:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
