import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.lab5 import orders

SAMPLE = Path(orders.__file__).with_name("orders.txt")


class OrdersTestCase(unittest.TestCase):
    def test_example_output(self):
        valid, errors = orders.process_orders(orders.read_orders(SAMPLE))
        self.assertEqual(
            valid,
            [
                "87459;Молоко x2, Яблоки x2, Хлеб;Иванов Иван Иванович;"
                "Московская область. Москва. улица Пушкина;+7-912-345-67-89;MAX",
                "31987;Сыр x2, Колбаса x2, Макароны;Петрова Анна;"
                "Ленинградская область. Санкт-Петербург. набережная реки Фонтанки;+7-921-456-78-90;MIDDLE",
                "72901;Чай x2, Кофе x2;Михайлов Сергей Петрович;Англия. Лондон. Бейкер-стрит;+4-207-946-09-58;LOW",
                "48276;Яблоки x2, Макароны;Алексеев Алексей Алексеевич;Лацио. Рим. Колизей;+3-061-234-56-78;MAX",
                "31987;Сыр x2, Колбаса x2, Макароны;Петрова Анна Сергеевна;"
                "Иль-де-Франс. Париж. Шанз-Элизе;+3-214-020-50-50;MIDDLE",
            ],
        )
        self.assertEqual(
            errors,
            [
                "56342;2;+4-989-234-56",
                "65829;2;+34-93-1234-567",
                "84756;2;+8-131-234-5678",
                "84756;1;Япония. Шибуя. Шибуя-кроссинг",
                "90385;1;no data",
            ],
        )

    def test_reports_both_missing_fields(self):
        item = orders.Order.from_line("00001;Сыр;Тестовый Покупатель; ; ;MAX\n")
        self.assertEqual(orders.process_orders([item]), ([], ["00001;2;no data", "00001;1;no data"]))

    def test_russia_aliases_priority_and_stability(self):
        template = "{};Чай;Тестовый Покупатель;{}. Регион. Город. Улица;+0-000-000-00-00;{}"
        items = [
            orders.Order.from_line(template.format(number, country, priority))
            for number, country, priority in [
                ("00001", "Австралия", "MAX"),
                ("00002", "Россия", "LOW"),
                ("00003", "Российская Федерация", "MIDDLE"),
                ("00004", "Россия", "MIDDLE"),
                ("00005", "Российская Федерация", "MAX"),
            ]
        ]
        valid, errors = orders.process_orders(items)
        self.assertEqual([line.split(";")[0] for line in valid], ["00005", "00003", "00004", "00002", "00001"])
        self.assertEqual(errors, [])

    def test_strict_phone_and_address(self):
        item = orders.Order.from_line("12345;Сыр;Тестовый Покупатель;А. . Б. В;+7-٩٢١-123-45-67;LOW")
        self.assertEqual(
            orders.process_orders([item]),
            ([], ["12345;2;+7-٩٢١-123-45-67", "12345;1;А. . Б. В"]),
        )

    def test_files_are_written_and_replaced(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / "result"
            orders.write_orders(SAMPLE, output)
            self.assertEqual(len((output / orders.VALID_FILENAME).read_text(encoding="utf-8").splitlines()), 5)
            self.assertEqual(len((output / orders.INVALID_FILENAME).read_text(encoding="utf-8").splitlines()), 5)
            empty = root / "empty.txt"
            empty.write_text("\n", encoding="utf-8")
            orders.write_orders(empty, output)
            self.assertEqual((output / orders.VALID_FILENAME).read_text(encoding="utf-8"), "")
            self.assertEqual((output / orders.INVALID_FILENAME).read_text(encoding="utf-8"), "")

    def test_malformed_row(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "orders.txt"
            source.write_text("\n12345;Продукты\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Строка 2"):
                list(orders.read_orders(source))
