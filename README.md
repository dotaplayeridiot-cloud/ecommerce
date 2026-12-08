# E-commerce core

Ядро интернет-магазина на Python: категории и товары как объекты.
Учебный проект домашних работ SkyPro по ООП.

## Установка

Требуются Python 3.15 и Poetry:

```bash
poetry install --with dev,lint
```

## Структура

- `src/models.py` — классы `Product` и `Category`.
- `tests/` — проверки классов и подсчёта количества.
- `main.py` — демонстрационный запуск.

## Проверки

```bash
poetry run pytest
poetry run flake8 src tests main.py
poetry run mypy src tests main.py
poetry run isort --check-only src tests main.py
```
