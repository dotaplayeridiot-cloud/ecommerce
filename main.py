"""Демонстрационный запуск ядра интернет-магазина."""

from pathlib import Path

from src.models import Category, CategoryIterator, LawnGrass, Product, Smartphone, load_categories_from_json

DATA_PATH = Path(__file__).resolve().parent / "data" / "products.json"


def main() -> None:
    """Создать товары, наследников и категории, показать их и общие счётчики."""
    smartphone = Smartphone(
        "Смартфон Galaxy S25",
        "Флагманский смартфон",
        79999.99,
        10,
        efficiency=95.5,
        model="Galaxy S25",
        memory=256,
        color="чёрный",
    )
    another_phone = Smartphone(
        "Смартфон Pixel 9",
        "Смартфон с камерой 50 Мп",
        64999.0,
        5,
        efficiency=91.0,
        model="Pixel 9",
        memory=128,
        color="белый",
    )
    laptop = Product("Ноутбук", "Ноутбук для работы", 129999.00, 4)
    grass = LawnGrass(
        "Трава газонная",
        "Семена газонной травы",
        1200.0,
        50,
        country="Россия",
        germination_period="7-14 дней",
        color="зелёный",
    )
    grass_second = LawnGrass(
        "Трава газонная Премиум",
        "Семена газонной травы премиум-класса",
        1800.0,
        20,
        country="Беларусь",
        germination_period="10-20 дней",
        color="зелёный",
    )

    electronics = Category("Электроника", "Гаджеты и техника", [smartphone])
    electronics.add_product(laptop)
    garden = Category("Сад", "Товары для дачи", [grass, grass_second])

    for category in (electronics, garden):
        print(f"Категория: {category.name} — {category.description}")
        print(category.products, end="")
        print(f"Итого: {category}")
        print()

    print("Товары категории через итератор:")
    for product in CategoryIterator(electronics):
        print(f"  {product}")
    print()

    print(f"Стоимость двух смартфонов: {smartphone + another_phone} руб.")
    print(f"Стоимость всей травы: {grass + grass_second} руб.")

    try:
        smartphone + grass
    except TypeError as error:
        print(f"Нельзя сложить разные классы: {error}")

    try:
        electronics.add_product("не товар")  # type: ignore[arg-type]
    except TypeError as error:
        print(f"Нельзя добавить посторонний объект: {error}")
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
