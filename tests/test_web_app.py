import json
import unittest
from pathlib import Path

from web_app import convert_data, ROOT


class ConversionTests(unittest.TestCase):
    def test_all_format_pairs(self):
        for source in ("csv", "json", "xml"):
            content = (ROOT / "data" / f"products.{source}").read_text(encoding="utf-8")
            baseline = convert_data(source, "json", content)
            for target in ("csv", "json", "xml"):
                with self.subTest(source=source, target=target):
                    converted = convert_data(source, target, content)
                    back = convert_data(target, "json", converted["result"])
                    self.assertEqual(json.loads(back["result"]), json.loads(baseline["result"]))
                    self.assertEqual(converted["count"], 2)
                    self.assertEqual(converted["total"], baseline["total"])
                    self.assertEqual(converted["average"], baseline["average"])

    def test_unicode_escaped_and_multiline(self):
        text = 'id,name,price,category\n1,"Товар, & < > ""назва""",12.5,"рядок\nдва"\n'
        xml = convert_data("csv", "xml", text)["result"]
        data = json.loads(convert_data("xml", "json", xml)["result"])["products"][0]
        self.assertEqual(data["name"], 'Товар, & < > "назва"')
        self.assertEqual(data["category"], "рядок\nдва")
        self.assertEqual(data["price"], 12.5)

    def test_empty_catalog(self):
        data = convert_data("json", "csv", '{"products":[]}')
        self.assertEqual(data["count"], 0)
        self.assertEqual(data["average"], 0)

    def test_invalid_data(self):
        for source, content in (
            ("csv", "id,name,price\n1,a,2"),
            ("json", '{"products": [{"id": 1}]}'),
            ("json", '{"products": [{"id": 1.5,"name":"a","price":2,"category":"x"}]}'),
            ("xml", "<other/>"),
            ("xml", '<!DOCTYPE products><products/>'),
            ("csv", "id,name,price,category\n1,a,nan,x"),
            ("csv", ""),
        ):
            with self.subTest(source=source, content=content):
                with self.assertRaises((ValueError, TypeError, KeyError)):
                    convert_data(source, "json", content)

    def test_xml_id_attribute(self):
        result = convert_data("xml", "json",
            '<products><product id="2"><name>A</name><price>2.5</price><category>B</category></product></products>')
        self.assertEqual(json.loads(result["result"])["products"][0]["id"], 2)


if __name__ == "__main__":
    unittest.main()
