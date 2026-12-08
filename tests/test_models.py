"""Проверки классов Product и Category, счётчиков и загрузки из JSON."""

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from src.models import Category, Product, load_categories_from_json

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "products.json"


@pytest.fixture(autouse=True)
def reset_counters() -> Iterator[None]:
    """Сбрасывать общие счётчики класса перед каждым тестом."""
    Category.category_count = 0
    Category.product_count = 0
    yield
    Category.category_count = 0
    Category.product_count = 0


@pytest.fixture
def products() -> list[Product]:
    """Создать два товара для тестов категории."""
    return [
        Product("Смартфон", "Флагманский смартфон", 79999.99, 10),
        Product("Ноутбук", "Ноутбук для работы", 129999.0, 4),
    ]


def test_product_initialization() -> None:
    """Product сохраняет название, описание, цену и количество."""
    product = Product("Чехол", "Силиконовый чехол", 1499.5, 35)

    assert product.name == "Чехол"
    assert product.description == "Силиконовый чехол"
    assert product.price == 1499.5
    assert product.quantity == 35


def test_product_repr() -> None:
    """Product имеет читаемое представление."""
    product = Product("Чехол", "Силиконовый чехол", 1499.5, 35)

    assert repr(product) == "Product(name='Чехол', price=1499.5, quantity=35)"


def test_category_initialization(products: list[Product]) -> None:
    """Category сохраняет название, описание и список объектов Product."""
    category = Category("Электроника", "Гаджеты и техника", products)

    assert category.name == "Электроника"
    assert category.description == "Гаджеты и техника"
    assert category.products == products
    assert all(isinstance(product, Product) for product in category.products)


def test_category_repr(products: list[Product]) -> None:
    """Category имеет читаемое представление с количеством товаров."""
    category = Category("Электроника", "Гаджеты и техника", products)

    assert repr(category) == "Category(name='Электроника', products=2)"


def test_category_count(products: list[Product]) -> None:
    """category_count увеличивается на единицу при создании каждой категории."""
    assert Category.category_count == 0

    Category("Электроника", "Гаджеты и техника", products)
    Category("Аксессуары", "Чехлы и кабели", [])
    Category("Книги", "Печатные издания", [])

    assert Category.category_count == 3


def test_product_count(products: list[Product]) -> None:
    """product_count суммирует длину списков товаров всех категорий."""
    Category("Электроника", "Гаджеты и техника", products)
    Category("Аксессуары", "Чехлы и кабели", [Product("Чехол", "Силиконовый чехол", 1499.5, 35)])
    Category("Книги", "Печатные издания", [])

    assert Category.product_count == 3


def test_counters_are_shared(products: list[Product]) -> None:
    """Счётчики доступны через каждый объект и хранят общую информацию."""
    first = Category("Электроника", "Гаджеты и техника", products)
    second = Category("Аксессуары", "Чехлы и кабели", [])

    assert first.category_count == 2
    assert second.category_count == 2
    assert first.product_count == 2
    assert second.product_count == 2


def test_load_categories_from_json() -> None:
    """Загрузка из JSON создаёт категории и товары и обновляет счётчики."""
    categories = load_categories_from_json(DATA_PATH)

    assert len(categories) == 2
    assert categories[0].name == "Смартфоны"
    assert len(categories[0].products) == 3
    assert all(isinstance(product, Product) for product in categories[0].products)
    assert Category.category_count == 2
    assert Category.product_count == 5


def test_load_categories_non_list(tmp_path: Path) -> None:
    """Корневое значение, не являющееся списком, даёт пустой результат."""
    path = tmp_path / "products.json"
    path.write_text(json.dumps({"name": "Смартфоны"}), encoding="utf-8")

    assert load_categories_from_json(path) == []
    assert Category.category_count == 0


def test_load_categories_skips_invalid_items(tmp_path: Path) -> None:
    """Не-словари среди категорий и товаров пропускаются."""
    data: list[Any] = [
        "текст",
        {"name": "Смартфоны", "description": "Телефоны", "products": [{"name": "Пиксель"}, "чехол"]},
    ]
    path = tmp_path / "products.json"
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    categories = load_categories_from_json(path)

    assert len(categories) == 1
    assert categories[0].products[0].name == "Пиксель"
    assert len(categories[0].products) == 1
    assert Category.product_count == 1


def test_load_categories_missing_file(tmp_path: Path) -> None:
    """Отсутствующий файл вызывает FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        load_categories_from_json(tmp_path / "missing.json")
