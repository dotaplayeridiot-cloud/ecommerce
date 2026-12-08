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
