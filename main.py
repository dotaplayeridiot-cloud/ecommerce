"""Демонстрационный запуск ядра интернет-магазина."""

from pathlib import Path

from src.models import Category, CategoryIterator, Product, load_categories_from_json

DATA_PATH = Path(__file__).resolve().parent / "data" / "products.json"


def main() -> None:
    """Создать товары и категории, показать их и общие счётчики."""
    smartphone = Product("Смартфон", "Флагманский смартфон", 79999.99, 10)
    laptop = Product("Ноутбук", "Ноутбук для работы", 129999.00, 4)
    cover = Product("Чехол", "Силиконовый чехол", 1499.50, 35)

    electronics = Category("Электроника", "Гаджеты и техника", [smartphone])
    electronics.add_product(laptop)
    accessories = Category("Аксессуары", "Чехлы и кабели", [])
    accessories.add_product(cover)

    for category in (electronics, accessories):
        print(f"Категория: {category.name} — {category.description}")
        print(category.products, end="")
        print(f"Итого: {category}")
        print()

    print("Товары категории через итератор:")
    for product in CategoryIterator(electronics):
        print(f"  {product}")
    print()

    print(f"Стоимость склада: {smartphone + laptop} руб.")
    print()

    created = Product.new_product(
        {"name": "Смартфон", "description": "Флагманский смартфон", "price": 84999.99, "quantity": 3},
        [smartphone],
    )
    print(f"После new_product: {created.name}, остаток {created.quantity}, цена {created.price}")
    print()

    print(f"Всего категорий: {Category.category_count}")
    print(f"Всего товаров: {Category.product_count}")

    print("\nЗагрузка категорий из JSON-файла:")
    for category in load_categories_from_json(DATA_PATH):
        print(category)
        print(category.products, end="")
    print(f"Всего категорий после загрузки: {Category.category_count}")
    print(f"Всего товаров после загрузки: {Category.product_count}")


if __name__ == "__main__":
    main()
