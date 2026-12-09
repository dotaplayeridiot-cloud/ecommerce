# E-commerce core

Ядро интернет-магазина на Python: категории и товары как объекты.
Учебный проект домашних работ SkyPro по ООП.

## Установка

Требуются Python 3.15 и Poetry:

```bash
poetry install --with dev,lint
```

## Структура

- `src/models.py` — классы `Product` и `Category`, загрузка данных из JSON.
- `data/products.json` — пример категорий и товаров для загрузки.
- `tests/` — проверки классов и подсчёта количества.
- `main.py` — демонстрационный запуск.

## Классы

`Product(name, description, price, quantity)` — товар: название, описание,
цена с копейками и количество в штуках.

`Category(name, description, products)` — категория со списком объектов
`Product`. В классе объявлены два общих атрибута:

- `Category.category_count` — количество созданных категорий;
- `Category.product_count` — суммарное количество товаров во всех категориях.

Атрибуты класса заполняются автоматически в `__init__`: каждый новый объект
увеличивает `category_count` на единицу и добавляет длину своего списка товаров
в `product_count`. Значения доступны через любой объект класса.

## Загрузка из JSON

`load_categories_from_json(path)` читает файл и создаёт объекты `Product`
и `Category`, увеличивая счётчики. Записи, не являющиеся словарями,
пропускаются.

```python
from src.models import Category, load_categories_from_json

categories = load_categories_from_json("data/products.json")
print(len(categories), Category.category_count, Category.product_count)
```

## Запуск

```bash
poetry run python main.py
```

## Проверки

```bash
poetry run pytest
poetry run flake8 src tests main.py
poetry run mypy src tests main.py
poetry run isort --check-only src tests main.py
```

Тесты проверяют инициализацию `Product` и `Category`, общие счётчики категорий
и товаров, загрузку из JSON и пропуск некорректных записей. Покрытие — 100%,
минимальный порог 76% задан в настройках pytest. HTML-отчёт о покрытии:
`coverage_html/index.html`.

## Режимы доступа (домашняя работа 14.2)

- `Category.__products` — приватный список товаров. Снаружи он доступен только
  через метод `add_product(product)`, который добавляет товар, ничего не
  возвращает и увеличивает `Category.product_count` на единицу.
- `Category.products` — геттер (`@property`), возвращает строку со всеми
  товарами категории. Каждый товар выводится по шаблону
  `Название продукта, 80 руб. Остаток: 15 шт.` и завершается переводом строки.
- `Product.new_product(product_data, products=None)` — класс-метод, создаёт
  товар из словаря `{name, description, price, quantity}`. Если передан список
  товаров и в нём есть товар с таким же названием, количество суммируется,
  а цена выбирается наибольшая; возвращается существующий объект.
- `Product.__price` — приватная цена с геттером и сеттером `price`. Нулевая
  и отрицательная цена не устанавливается: выводится сообщение
  «Цена не должна быть нулевая или отрицательная».

Тесты проверяют приватность списка товаров, формат геттера, добавление товара
и счётчики, создание товара из словаря с объединением дубликатов, а также
геттер и сеттер цены. Покрытие — 100%.

## Магические методы (домашняя работа 15.1)

- `Product.__str__` возвращает строку `Название продукта, X руб. Остаток: X шт.`
- `Category.__str__` возвращает строку `Название категории, количество продуктов: X шт.`,
  где X — сумма `quantity` всех товаров категории.
- `Product.__add__` возвращает полную стоимость двух товаров на складе
  (цена × количество каждого); для объектов другого типа вызывается `TypeError`.
- Геттер `Category.products` собирается из строкового представления товаров.
- `CategoryIterator(category)` — дополнительное задание: перебирает товары
  одной категории в цикле `for` и поднимает `StopIteration` в конце.

```python
from src.models import Category, CategoryIterator, Product

first = Product("Смартфон", "Флагман", 100.0, 10)
second = Product("Ноутбук", "Для работы", 200.0, 2)
print(first)            # Смартфон, 100 руб. Остаток: 10 шт.
print(first + second)   # 1400.0

category = Category("Электроника", "Гаджеты", [first, second])
print(category)         # Электроника, количество продуктов: 12 шт.
for product in CategoryIterator(category):
    print(product)
```

Тесты проверяют строковые представления, сумму стоимостей, ошибку сложения
с посторонним объектом и работу итератора. Покрытие — 100%.

## Наследование (домашняя работа 16.1)

- `Smartphone(Product)` — смартфон с дополнительными атрибутами
  `efficiency`, `model`, `memory`, `color`.
- `LawnGrass(Product)` — газонная трава с атрибутами `country`,
  `germination_period`, `color`.
- `Product.__add__` складывает только товары одного класса: проверка через
  `type()`, при разных классах (например, смартфон и трава) — `TypeError`.
- `Category.add_product` принимает только `Product` и его наследников
  (проверка через `isinstance`). Для посторонних объектов — `TypeError`,
  счётчик товаров при этом не меняется.

```python
from src.models import LawnGrass, Smartphone

phone = Smartphone("Galaxy S25", "Флагман", 79999.99, 10,
                   efficiency=95.5, model="Galaxy S25", memory=256, color="чёрный")
grass = LawnGrass("Трава газонная", "Семена", 1200.0, 50,
                  country="Россия", germination_period="7-14 дней", color="зелёный")

phone + phone  # ок
phone + grass  # TypeError
```

Тесты проверяют инициализацию наследников, сложение товаров одного класса,
запрет сложения разных классов и защиту `add_product`. Покрытие — 100%.

## Абстрактные классы и миксины (домашняя работа 16.2)

- `BaseProduct(ABC)` — общий предок товаров: свойства `name`, `description`,
  `quantity`, приватная цена с геттером и сеттером, методы `__str__`, `__add__`
  и абстрактный метод `total_cost()`.
- `Product(CreationInfoMixin, BaseProduct)` — конкретный товар, реализует
  `total_cost()` (цена × количество) и `new_product()`.
- `CreationInfoMixin` — миксин: при создании объекта печатает его класс
  и переданные аргументы, например
  `Product('Продукт1', 'Описание продукта', 1200, 10)`.
- «Смартфон» и «Трава газонная» наследуются только от `Product` и получают
  функциональность абстрактного класса.

```python
from src.models import Product

product = Product("Продукт1", "Описание продукта", 1200, 10)  # печатает параметры создания
print(product)          # Продукт1, 1200 руб. Остаток: 10 шт.
print(product.total_cost())  # 12000.0
```

Тесты проверяют абстрактность `BaseProduct`, порядок наследования и миксина,
печать параметров при создании товара и наследников, а также `total_cost()`.
Покрытие — 100%.

## Исключения (домашняя работа 17.1)

- `BaseProduct.__init__` выбрасывает `ValueError` с сообщением
  «Товар с нулевым количеством не может быть добавлен», если `quantity == 0`.
- `Category.average_price()` возвращает средний ценник товаров категории:
  сумма цен делится на количество товаров. Если товаров нет, деление на ноль
  перехватывается через `try/except` и возвращается `0`.

```python
from src.models import Category, Product

try:
    Product("Товар", "Описание", 100.0, 0)
except ValueError as error:
    print(error)  # Товар с нулевым количеством не может быть добавлен

category = Category("Электроника", "Гаджеты", [Product("Смартфон", "", 100.0, 1)])
print(category.average_price())                  # 100.0
print(Category("Пусто", "Нет товаров", []).average_price())  # 0
```

Тесты проверяют исключение при нулевом количестве, среднюю цену категории
и безопасный возврат нуля для пустой категории. Покрытие — 100%.
