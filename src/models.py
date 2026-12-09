"""Классы товара и категории для ядра интернет-магазина."""

import json
from abc import ABC, abstractmethod
from os import PathLike
from typing import Any


def _format_price(price: float) -> str:
    """Показать цену без лишних нулей после запятой."""
    text = f"{price:.2f}".rstrip("0").rstrip(".")
    return text or "0"


class CreationInfoMixin:
    """Миксин, который печатает параметры создаваемого объекта."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Напечатать класс и аргументы, затем выполнить обычную инициализацию."""
        print(f"{type(self).__name__}{args}")
        super().__init__(*args, **kwargs)


class BaseProduct(ABC):
    """Абстрактный базовый класс товара с общей для всех товаров логикой."""

    name: str
    description: str
    quantity: int

    def __init__(self, name: str, description: str, price: float, quantity: int) -> None:
        """Сохранить общие свойства товара.

        Товар с нулевым количеством создать нельзя: вызывается ValueError
        с сообщением о том, что такой товар не может быть добавлен.
        """
        if quantity == 0:
            raise ValueError("Товар с нулевым количеством не может быть добавлен")
        self.name = name
        self.description = description
        self.__price = price
        self.quantity = quantity

    @property
    def price(self) -> float:
        """Вернуть цену товара."""
        return self.__price

    @price.setter
    def price(self, new_price: float) -> None:
        """Обновить цену товара, если она положительная.

        Нулевая и отрицательная цена не устанавливается: в консоль выводится
        сообщение об ошибке, значение приватного атрибута не меняется.
        """
        if new_price <= 0:
            print("Цена не должна быть нулевая или отрицательная")
            return
        self.__price = new_price

    def __str__(self) -> str:
        """Вернуть строку «Название продукта, X руб. Остаток: X шт.»."""
        return f"{self.name}, {_format_price(self.price)} руб. Остаток: {self.quantity} шт."

    def __add__(self, other: object) -> float:
        """Вернуть полную стоимость двух товаров одного класса на складе.

        Складываются стоимости товаров на складе. Складывать можно только
        товары одного класса: для посторонних объектов и для разных
        классов-наследников вызывается TypeError.
        """
        if not isinstance(other, BaseProduct):
            raise TypeError("Складывать можно только объекты Product")
        if type(self) is not type(other):
            raise TypeError("Складывать можно только товары одного класса")
        return self.total_cost() + other.total_cost()

    @abstractmethod
    def total_cost(self) -> float:
        """Вернуть стоимость товара на складе."""


class Product(CreationInfoMixin, BaseProduct):
    """Товар интернет-магазина."""

    def __repr__(self) -> str:
        """Вернуть читаемое представление товара."""
        return f"Product(name={self.name!r}, price={self.price!r}, quantity={self.quantity!r})"

    def total_cost(self) -> float:
        """Вернуть стоимость товара на складе: цена × количество."""
        return self.price * self.quantity

    @classmethod
    def new_product(cls, product_data: dict[str, Any], products: list["Product"] | None = None) -> "Product":
        """Создать товар из словаря с полями name, description, price и quantity.

        Если передан список уже созданных товаров и в нём есть товар с таким же
        названием, количество суммируется, а цена выбирается наибольшая.
        В этом случае возвращается существующий объект.
        """
        name = str(product_data["name"])
        description = str(product_data.get("description", ""))
        price = float(product_data["price"])
        quantity = int(product_data["quantity"])

        for product in products or []:
            if product.name == name:
                product.quantity += quantity
                if price > product.price:
                    product.price = price
                return product
        return cls(name, description, price, quantity)


class Smartphone(Product):
    """Смартфон — товар с характеристиками устройства."""

    efficiency: float
    model: str
    memory: int
    color: str

    def __init__(
        self,
        name: str,
        description: str,
        price: float,
        quantity: int,
        efficiency: float,
        model: str,
        memory: int,
        color: str,
    ) -> None:
        """Сохранить свойства товара и характеристики смартфона."""
        super().__init__(name, description, price, quantity)
        self.efficiency = efficiency
        self.model = model
        self.memory = memory
        self.color = color


class LawnGrass(Product):
    """Трава газонная — товар с характеристиками посева."""

    country: str
    germination_period: str
    color: str

    def __init__(
        self,
        name: str,
        description: str,
        price: float,
        quantity: int,
        country: str,
        germination_period: str,
        color: str,
    ) -> None:
        """Сохранить свойства товара и характеристики газонной травы."""
        super().__init__(name, description, price, quantity)
        self.country = country
        self.germination_period = germination_period
        self.color = color


class Category:
    """Категория товаров с общими для всех объектов счётчиками."""

    category_count: int = 0
    product_count: int = 0

    name: str
    description: str

    def __init__(self, name: str, description: str, products: list[Product]) -> None:
        """Сохранить категорию и увеличить общие счётчики категорий и товаров."""
        self.name = name
        self.description = description
        self.__products = products

        Category.category_count += 1
        Category.product_count += len(products)

    def __repr__(self) -> str:
        """Вернуть читаемое представление категории."""
        return f"Category(name={self.name!r}, products={len(self.__products)})"

    def __str__(self) -> str:
        """Вернуть строку «Название, количество продуктов: X шт.»."""
        total_quantity = sum(product.quantity for product in self.__products)
        return f"{self.name}, количество продуктов: {total_quantity} шт."

    def add_product(self, product: Product) -> None:
        """Добавить товар в приватный список товаров категории.

        Метод ничего не возвращает и увеличивает общий счётчик товаров на 1.
        Добавлять можно только объекты Product и его наследников, иначе
        вызывается TypeError.
        """
        if not isinstance(product, Product):
            raise TypeError("В категорию можно добавлять только объекты Product и его наследников")
        self.__products.append(product)
        Category.product_count += 1

    def _products_for_iteration(self) -> list[Product]:
        """Вернуть приватный список товаров для внутреннего итератора."""
        return self.__products

    @property
    def products(self) -> str:
        """Вернуть строку со всеми товарами категории.

        Каждый товар выводится через своё строковое представление
        и завершается переводом строки.
        """
        return "".join(f"{product}\n" for product in self.__products)

    def average_price(self) -> float:
        """Вернуть средний ценник всех товаров категории.

        Сумма цен товаров делится на количество товаров в категории.
        Если товаров нет, деление на ноль перехватывается и возвращается ноль.
        """
        try:
            total_price = sum(product.price for product in self.__products)
            return total_price / len(self.__products)
        except ZeroDivisionError:
            return 0


class CategoryIterator:
    """Итератор по товарам одной категории.

    Позволяет перебирать товары категории в цикле for:
    ``for product in CategoryIterator(category): ...``.
    """

    def __init__(self, category: Category) -> None:
        """Запомнить товары категории и начать перебор с первого."""
        self._products = category._products_for_iteration()
        self._index = 0

    def __iter__(self) -> "CategoryIterator":
        """Вернуть сам итератор."""
        return self

    def __next__(self) -> Product:
        """Вернуть очередной товар категории или завершить перебор."""
        if self._index >= len(self._products):
            raise StopIteration
        product = self._products[self._index]
        self._index += 1
        return product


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
