import argparse
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Iterator, List, Optional, Tuple

PHONE_PATTERN = re.compile(r"\+[0-9]-[0-9]{3}-[0-9]{3}-[0-9]{2}-[0-9]{2}")
PRIORITIES = {"MAX": 0, "MIDDLE": 1, "LOW": 2}
VALID_FILENAME = "order_country.txt"
INVALID_FILENAME = "non_valid_orders.txt"


@dataclass(frozen=True)
class Order:
    number: str
    products: str
    customer: str
    address: str
    phone: str
    priority: str

    @classmethod
    def from_line(cls, line: str) -> "Order":
        return cls(*(field.strip() for field in line.rstrip("\r\n").split(";")))


@dataclass(frozen=True)
class Address:
    country: str
    region: str
    city: str
    street: str

    @classmethod
    def parse(cls, text: str) -> Optional["Address"]:
        parts = [part.strip() for part in text.split(". ")]
        if len(parts) != 4 or not all(parts):
            return None
        return cls(*parts)

    def without_country(self) -> str:
        return ". ".join((self.region, self.city, self.street))


def format_products(products: str) -> str:
    counts = Counter(name.strip() for name in products.split(","))
    return ", ".join(f"{name} x{count}" if count > 1 else name for name, count in counts.items())


def country_key(country: str) -> str:
    name = country.casefold()
    return "" if name in {"россия", "российская федерация"} else name


def read_orders(source: Path) -> Iterator[Order]:
    with source.open(encoding="utf-8-sig") as file:
        for line_number, line in enumerate(file, start=1):
            if line.strip():
                try:
                    yield Order.from_line(line)
                except TypeError as error:
                    raise ValueError(f"Строка {line_number}: ожидалось шесть полей заказа") from error


def process_orders(orders: Iterable[Order]) -> Tuple[List[str], List[str]]:
    valid = []
    errors = []

    for order in orders:
        address = Address.parse(order.address)
        phone_valid = PHONE_PATTERN.fullmatch(order.phone) is not None

        if not phone_valid:
            errors.append(f"{order.number};2;{order.phone or 'no data'}")
        if address is None:
            errors.append(f"{order.number};1;{order.address or 'no data'}")
        if phone_valid and address is not None:
            line = ";".join(
                (
                    order.number,
                    format_products(order.products),
                    order.customer,
                    address.without_country(),
                    order.phone,
                    order.priority,
                )
            )
            valid.append((country_key(address.country), PRIORITIES[order.priority], line))

    valid.sort(key=lambda entry: (entry[0], entry[1]))
    return [line for _, _, line in valid], errors


def write_orders(source: Path, output_dir: Path) -> None:
    valid, errors = process_orders(read_orders(source))
    output_dir.mkdir(parents=True, exist_ok=True)
    for filename, lines in ((VALID_FILENAME, valid), (INVALID_FILENAME, errors)):
        with (output_dir / filename).open("w", encoding="utf-8", newline="\n") as file:
            file.writelines(f"{line}\n" for line in lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Проверка и сортировка заказов магазина")
    parser.add_argument("source", type=Path, nargs="?", default=Path(__file__).with_name("orders.txt"))
    parser.add_argument("--output-dir", type=Path, default=Path.cwd())
    args = parser.parse_args()
    write_orders(args.source, args.output_dir)


if __name__ == "__main__":
    main()
