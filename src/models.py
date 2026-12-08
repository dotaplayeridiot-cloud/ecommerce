"""Классы товара и категории для ядра интернет-магазина."""

import json
from os import PathLike
from typing import Any


class Product:
    """Товар интернет-магазина."""

    name: str
    description: str
    price: float
    quantity: int

    def __init__(self, name: str, description: str, price: float, quantity: int) -> None:
        """Сохранить название, описание, цену и количество товара."""
        self.name = name
        self.description = description
        self.price = price
        self.quantity = quantity

    def __repr__(self) -> str:
        """Вернуть читаемое представление товара."""
        return f"Product(name={self.name!r}, price={self.price!r}, quantity={self.quantity!r})"


class Category:
    """Категория товаров с общими для всех объектов счётчиками."""

    category_count: int = 0
    product_count: int = 0

    name: str
    description: str
    products: list[Product]

    def __init__(self, name: str, description: str, products: list[Product]) -> None:
        """Сохранить категорию и увеличить общие счётчики категорий и товаров."""
        self.name = name
        self.description = description
        self.products = products

        Category.category_count += 1
        Category.product_count += len(products)

    def __repr__(self) -> str:
        """Вернуть читаемое представление категории."""
        return f"Category(name={self.name!r}, products={len(self.products)})"


def load_categories_from_json(file_path: str | PathLike[str]) -> list[Category]:
    """Прочитать категории с товарами из JSON-файла и создать объекты классов.

    Ожидается список объектов с полями name, description и products, где каждый
    товар содержит name, description, price и quantity. Записи, не являющиеся
    словарями, пропускаются. При создании объектов счётчики Category
    увеличиваются на количество прочитанных категорий и товаров.
    """
    with open(file_path, encoding="utf-8") as json_file:
        data: Any = json.load(json_file)
    if not isinstance(data, list):
        return []

    categories: list[Category] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        products = [
            Product(
                name=str(product.get("name", "")),
                description=str(product.get("description", "")),
                price=float(product.get("price", 0)),
                quantity=int(product.get("quantity", 0)),
            )
            for product in item.get("products", [])
            if isinstance(product, dict)
        ]
        categories.append(
            Category(
                name=str(item.get("name", "")),
                description=str(item.get("description", "")),
                products=products,
            )
        )
    return categories
