"""Проверки классов Product и Category, счётчиков, геттеров и сеттеров."""

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from src.models import (
    BaseProduct,
    Category,
    CategoryIterator,
    CreationInfoMixin,
    LawnGrass,
    Product,
    Smartphone,
    load_categories_from_json,
)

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


def test_product_price_setter_positive() -> None:
    """Положительная цена обновляет приватный атрибут."""
    product = Product("Чехол", "Силиконовый чехол", 1499.5, 35)

    product.price = 1999.0

    assert product.price == 1999.0


@pytest.mark.parametrize("new_price", [0, -1, -1499.5])
def test_product_price_setter_rejects_not_positive(new_price: float, capsys: pytest.CaptureFixture[str]) -> None:
    """Нулевая и отрицательная цена не устанавливается, выводится сообщение."""
    product = Product("Чехол", "Силиконовый чехол", 1499.5, 35)

    product.price = new_price

    assert product.price == 1499.5
    assert "Цена не должна быть нулевая или отрицательная" in capsys.readouterr().out


def test_new_product_from_dict() -> None:
    """Класс-метод создаёт новый объект Product из словаря."""
    product = Product.new_product(
        {"name": "Планшет", "description": "Планшет для чтения", "price": 25999.0, "quantity": 6}
    )

    assert isinstance(product, Product)
    assert product.name == "Планшет"
    assert product.description == "Планшет для чтения"
    assert product.price == 25999.0
    assert product.quantity == 6


def test_new_product_merges_duplicate() -> None:
    """Дубликат по названию суммирует количество и берёт большую цену."""
    existing = Product("Смартфон", "Флагманский смартфон", 79999.99, 10)

    product = Product.new_product(
        {"name": "Смартфон", "description": "Флагманский смартфон", "price": 84999.99, "quantity": 3},
        [existing],
    )

    assert product is existing
    assert product.quantity == 13
    assert product.price == 84999.99


def test_new_product_keeps_higher_existing_price() -> None:
    """Если новая цена ниже, у дубликата остаётся прежняя цена."""
    existing = Product("Смартфон", "Флагманский смартфон", 79999.99, 10)

    product = Product.new_product({"name": "Смартфон", "price": 50000.0, "quantity": 3}, [existing])

    assert product is existing
    assert product.quantity == 13
    assert product.price == 79999.99


def test_new_product_scans_existing_products() -> None:
    """При поиске дубликата просматриваются все товары списка."""
    existing = Product("Ноутбук", "Ноутбук для работы", 129999.0, 4)

    product = Product.new_product({"name": "Смартфон", "price": 79999.99, "quantity": 10}, [existing])

    assert product.name == "Смартфон"
    assert product.quantity == 10
    assert existing.quantity == 4


def test_category_initialization(products: list[Product]) -> None:
    """Category сохраняет название, описание и товары в приватном атрибуте."""
    category = Category("Электроника", "Гаджеты и техника", products)

    assert category.name == "Электроника"
    assert category.description == "Гаджеты и техника"
    assert isinstance(category.products, str)
    for product in products:
        assert product.name in category.products


def test_category_repr(products: list[Product]) -> None:
    """Category имеет читаемое представление с количеством товаров."""
    category = Category("Электроника", "Гаджеты и техника", products)

    assert repr(category) == "Category(name='Электроника', products=2)"


def test_products_getter_format() -> None:
    """Геттер выводит товары строго по шаблону с переводом строки."""
    category = Category(
        "Аксессуары",
        "Чехлы",
        [Product("Чехол", "Силиконовый чехол", 80.0, 15), Product("Кабель", "USB-C", 1499.5, 7)],
    )

    assert category.products == "Чехол, 80 руб. Остаток: 15 шт.\nКабель, 1499.5 руб. Остаток: 7 шт.\n"


def test_products_getter_zero_price() -> None:
    """Нулевая цена в геттере выводится как 0 руб."""
    category = Category("Аксессуары", "Чехлы", [Product("Подарок", "Бесплатный чехол", 0.0, 1)])

    assert category.products == "Подарок, 0 руб. Остаток: 1 шт.\n"


def test_add_product(products: list[Product]) -> None:
    """add_product добавляет товар и увеличивает счётчик товаров."""
    category = Category("Электроника", "Гаджеты и техника", [])
    product = products[0]

    category.add_product(product)

    assert product.name in category.products
    assert Category.product_count == 1


def test_category_count(products: list[Product]) -> None:
    """category_count увеличивается на единицу при создании каждой категории."""
    assert Category.category_count == 0

    Category("Электроника", "Гаджеты и техника", products)
    Category("Аксессуары", "Чехлы и кабели", [])
    Category("Книги", "Печатные издания", [])

    assert Category.category_count == 3


def test_product_count(products: list[Product]) -> None:
    """product_count суммирует товары всех категорий, включая add_product."""
    Category("Электроника", "Гаджеты и техника", products)
    accessories = Category("Аксессуары", "Чехлы и кабели", [])
    accessories.add_product(Product("Чехол", "Силиконовый чехол", 1499.5, 35))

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
    assert "Galaxy A55" in categories[0].products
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
        {
            "name": "Смартфоны",
            "description": "Телефоны",
            "products": [{"name": "Пиксель", "price": 100, "quantity": 5}, "чехол"],
        },
    ]
    path = tmp_path / "products.json"
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    categories = load_categories_from_json(path)

    assert len(categories) == 1
    assert "Пиксель" in categories[0].products
    assert Category.product_count == 1


def test_load_categories_missing_file(tmp_path: Path) -> None:
    """Отсутствующий файл вызывает FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        load_categories_from_json(tmp_path / "missing.json")


def test_product_str() -> None:
    """str(Product) возвращает «Название, X руб. Остаток: X шт.»."""
    product = Product("Чехол", "Силиконовый чехол", 80.0, 15)

    assert str(product) == "Чехол, 80 руб. Остаток: 15 шт."


def test_category_str() -> None:
    """str(Category) суммирует количество всех товаров на складе."""
    category = Category(
        "Электроника",
        "Гаджеты",
        [Product("Смартфон", "", 100.0, 10), Product("Ноутбук", "", 200.0, 2)],
    )

    assert str(category) == "Электроника, количество продуктов: 12 шт."


def test_product_add() -> None:
    """__add__ возвращает полную стоимость двух товаров."""
    first = Product("Смартфон", "", 100.0, 10)
    second = Product("Ноутбук", "", 200.0, 2)

    assert first + second == 1400.0


def test_product_add_type_error() -> None:
    """Складывать товар с посторонним объектом нельзя."""
    product = Product("Смартфон", "", 100.0, 1)

    with pytest.raises(TypeError, match="только объекты Product"):
        product + 5


def test_category_iterator(products: list[Product]) -> None:
    """Итератор перебирает все товары категории в порядке добавления."""
    category = Category("Электроника", "Гаджеты", products)

    assert [product.name for product in CategoryIterator(category)] == ["Смартфон", "Ноутбук"]


def test_category_iterator_empty() -> None:
    """Для пустой категории итератор сразу завершается."""
    category = Category("Пусто", "Нет товаров", [])

    assert list(CategoryIterator(category)) == []


def test_category_iterator_stop_iteration(products: list[Product]) -> None:
    """После последнего товара поднимается StopIteration."""
    iterator = CategoryIterator(Category("Электроника", "Гаджеты", products))
    next(iterator)
    next(iterator)

    with pytest.raises(StopIteration):
        next(iterator)


def test_smartphone_initialization() -> None:
    """Smartphone наследует Product и хранит характеристики устройства."""
    phone = Smartphone(
        "Смартфон",
        "Флагман",
        79999.99,
        10,
        efficiency=95.5,
        model="Galaxy S25",
        memory=256,
        color="чёрный",
    )

    assert isinstance(phone, Product)
    assert phone.name == "Смартфон"
    assert phone.description == "Флагман"
    assert phone.price == 79999.99
    assert phone.quantity == 10
    assert phone.efficiency == 95.5
    assert phone.model == "Galaxy S25"
    assert phone.memory == 256
    assert phone.color == "чёрный"


def test_lawn_grass_initialization() -> None:
    """LawnGrass наследует Product и хранит характеристики посева."""
    grass = LawnGrass(
        "Трава газонная",
        "Семена",
        1200.0,
        50,
        country="Россия",
        germination_period="7-14 дней",
        color="зелёный",
    )

    assert isinstance(grass, Product)
    assert grass.name == "Трава газонная"
    assert grass.price == 1200.0
    assert grass.quantity == 50
    assert grass.country == "Россия"
    assert grass.germination_period == "7-14 дней"
    assert grass.color == "зелёный"


def test_add_products_of_same_class() -> None:
    """Товары одного класса складываются по общей формуле."""
    first = Smartphone("A", "", 100.0, 10, efficiency=90.0, model="A", memory=128, color="чёрный")
    second = Smartphone("B", "", 200.0, 2, efficiency=80.0, model="B", memory=64, color="белый")

    assert first + second == 1400.0


def test_add_different_classes_raises() -> None:
    """Смартфон и газонную траву сложить нельзя."""
    phone = Smartphone("Смартфон", "", 100.0, 1, efficiency=90.0, model="A", memory=128, color="чёрный")
    grass = LawnGrass("Трава", "", 200.0, 2, country="Россия", germination_period="7 дней", color="зелёный")

    with pytest.raises(TypeError, match="одного класса"):
        phone + grass


def test_add_product_and_subclass_raises() -> None:
    """Базовый Product и наследника складывать нельзя."""
    product = Product("Товар", "", 100.0, 1)
    phone = Smartphone("Смартфон", "", 100.0, 1, efficiency=90.0, model="A", memory=128, color="чёрный")

    with pytest.raises(TypeError, match="одного класса"):
        product + phone


def test_add_product_rejects_non_product() -> None:
    """В категорию нельзя добавить объект, не являющийся товаром."""
    category = Category("Электроника", "Гаджеты", [])

    with pytest.raises(TypeError, match="только объекты Product"):
        category.add_product("строка")  # type: ignore[arg-type]

    assert Category.product_count == 0


def test_add_product_accepts_subclasses() -> None:
    """В категорию добавляются объекты Product и его наследников."""
    category = Category("Электроника", "Гаджеты", [])
    phone = Smartphone("Смартфон", "", 100.0, 1, efficiency=90.0, model="A", memory=128, color="чёрный")
    grass = LawnGrass("Трава", "", 200.0, 2, country="Россия", germination_period="7 дней", color="зелёный")

    category.add_product(phone)
    category.add_product(grass)

    assert Category.product_count == 2
    assert phone.name in category.products
    assert grass.name in category.products


def test_base_product_is_abstract() -> None:
    """Абстрактный базовый класс нельзя создать напрямую."""
    with pytest.raises(TypeError):
        BaseProduct("Товар", "Описание", 100.0, 1)  # type: ignore[abstract]


def test_product_inherits_base_product_and_mixin() -> None:
    """Product наследует абстрактный класс и миксин в правильном порядке."""
    assert issubclass(Product, BaseProduct)
    assert issubclass(Product, CreationInfoMixin)

    mro = Product.__mro__
    assert mro.index(CreationInfoMixin) < mro.index(BaseProduct)


def test_subclasses_inherit_only_product() -> None:
    """Смартфон и трава газонная наследуются только от Product."""
    assert Smartphone.__bases__ == (Product,)
    assert LawnGrass.__bases__ == (Product,)


def test_mixin_prints_created_product(capsys: pytest.CaptureFixture[str]) -> None:
    """При создании товара печатаются класс и переданные аргументы."""
    Product("Продукт1", "Описание продукта", 1200, 10)

    output = capsys.readouterr().out

    assert "Product('Продукт1', 'Описание продукта', 1200, 10)" in output


def test_mixin_prints_created_smartphone(capsys: pytest.CaptureFixture[str]) -> None:
    """Миксин работает и для наследников Product."""
    Smartphone("Смартфон", "Флагман", 79999.99, 10, efficiency=95.5, model="S25", memory=256, color="чёрный")

    output = capsys.readouterr().out

    assert "Smartphone('Смартфон', 'Флагман', 79999.99, 10)" in output


def test_total_cost() -> None:
    """total_cost считает стоимость товара на складе."""
    product = Product("Товар", "Описание", 100.0, 10)

    assert product.total_cost() == 1000.0


def test_product_zero_quantity_raises() -> None:
    """Товар с нулевым количеством создать нельзя."""
    with pytest.raises(ValueError, match="Товар с нулевым количеством не может быть добавлен"):
        Product("Товар", "Описание", 100.0, 0)


def test_average_price() -> None:
    """average_price считает среднее арифметическое цен товаров."""
    category = Category(
        "Электроника",
        "Гаджеты",
        [Product("Смартфон", "", 100.0, 1), Product("Ноутбук", "", 200.0, 2)],
    )

    assert category.average_price() == 150.0


def test_average_price_empty_category() -> None:
    """Пустая категория возвращает ноль вместо деления на ноль."""
    category = Category("Пусто", "Нет товаров", [])

    assert category.average_price() == 0
