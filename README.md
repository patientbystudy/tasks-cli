# tasks-cli

[![Tests](https://github.com/patientbystudy/tasks-cli/actions/workflows/tests.yml/badge.svg)](https://github.com/patientbystudy/tasks-cli/actions/workflows/tests.yml)

Консольная утилита (CLI) для фильтрации, конвейерной обработки и статистического анализа списка задач.  
Проект построен на базе модульного пакета `taskscli` с поддержкой логирования в файл и безопасной обработкой ошибок ввода-вывода.

- **Репозиторий:** https://github.com/patientbystudy/tasks-cli

---

## Вариант и предметная область

- **Вариант ЛР № 8:** `Closure_2`
- **Предметная область:** Задачи (Task Tracker), тип входных данных — `list[dict]`.
- **Обоснование формата входных данных:** выбрано расширение `.json`, так как каждая задача представляет собой структурированную запись с несколькими разнотипными полями (`title`, `priority`, `status`, `days_to_deadline`).

---

## Структура проекта

```text
tasks-cli/
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── main.py
├── data/
│   ├── input.json          # входные данные (в репозитории)
│   ├── output.json         # результат работы (в .gitignore)
│   └── app.log             # журнал работы (в .gitignore)
├── examples/
│   └── demo_usage.sh       # примеры запуска утилиты
├── src/
│   └── taskscli/
│       ├── __init__.py
│       ├── factories/
│       │   ├── __init__.py
│       │   └── filters.py
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── board.py
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py
└── tests/
    ├── __init__.py
    ├── test_factories.py
    ├── test_decorators.py
    ├── test_analyzers.py
    └── test_pipeline.py
```

---

## Установка и требования

- **Требования:** Python **3.10** или выше (используется только стандартная библиотека Python, внешние зависимости не требуются).
- Клонирование и переход в каталог проекта:

```bash
git clone https://github.com/patientbystudy/tasks-cli
cd tasks-cli
```

---

## Примеры запуска

1. Вывод справки со списком аргументов:
```bash
python3 main.py --help
```

2. Конвейерная фильтрация задач (`process`) с подробным выводом (`--verbose`):
```bash
python3 main.py -i data/input.json -o data/output.json --mode process --status open --min-priority 3 -v
```

3. Фильтрация по сроку до дедлайна (`--days-left`):
```bash
python3 main.py -i data/input.json -o data/output.json --days-left 2
```

4. Анализ через доску задач (`analyze`) с выводом истории операций:
```bash
python3 main.py -i data/input.json --mode analyze --status open
```

5. Расчёт сводной статистики (`stats`):
```bash
python3 main.py -i data/input.json --mode stats
```

В режиме `stats` рассчитываются 4 показателя предметной области: общее количество задач (`total_tasks`), диапазон приоритетов (`priority_range`), список уникальных статусов (`unique_statuses`) и средний остаток дней до дедлайна (`avg_days_to_deadline`).

---

## Формат входного файла

Входной файл `data/input.json` содержит JSON-массив объектов со следующими полями:

```json
[
  {
    "title": "Подготовить отчёт по ЛР 10",
    "priority": 5,
    "status": "open",
    "days_to_deadline": 1
  },
  {
    "title": "Настроить GitHub Actions",
    "priority": 3,
    "status": "open",
    "days_to_deadline": 4
  }
]
```

---

## Таблица аргументов CLI

| Аргумент | Короткий | Тип | Обязательный | По умолчанию | Описание |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `--input` | `-i` | `str` | Да | — | Путь к входному JSON-файлу со списком задач |
| `--output` | `-o` | `str` | Нет | `data/output.json` | Путь к выходному JSON-файлу |
| `--mode` | `-m` | `str` (`choices`) | Нет | `process` | Режим работы: `process`, `analyze` или `stats` |
| `--verbose` | `-v` | флаг | Нет | `False` | Подробный вывод шагов конвейера и декораторов |
| `--min-priority` | — | `int` | Нет | `None` | Фильтр по минимальному приоритету задачи |
| `--status` | — | `str` | Нет | `None` | Фильтр по статусу задачи (`open`, `in_progress`, `done`) |
| `--days-left` | — | `int` | Нет | `None` | Фильтр по максимальному числу дней до дедлайна |
| `--help` | `-h` | — | Нет | — | Вывод справки по аргументам |

---

## Запуск тестов

Запуск всех модульных тестов из корня проекта:

```bash
python3 -m unittest discover tests -v
```

Проверка импорта пакета из корня проекта:

```bash
PYTHONPATH=src python3 -c "from taskscli.factories import create_priority_filter; print(create_priority_filter(3))"
```

---

## Автор

- **Автор:** Игнат Вихарев
- **Группа:** ИТ-5

---

## Бонусные возможности

1. **Установка как CLI-команды (`pyproject.toml`):**
   ```bash
   pip install -e .
   tasks-cli -i data/input.json --mode stats
   ```
2. **Экспорт в формат CSV (`--format csv`):**
   ```bash
   python3 main.py -i data/input.json -o data/output.csv --format csv --status open
   ```
3. **Конфигурационный файл (`--config config.json`):**
   ```bash
   python3 main.py -i data/input.json --config config.json
   ```
