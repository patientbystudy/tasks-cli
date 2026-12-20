# Отчёт по лабораторной работе № 10

- **Автор:** Игнат Вихарев (группа ИТ-5)
- **Репозиторий:** https://github.com/patientbystudy/tasks-cli

## 1. Вариант и предметная область
- **Вариант ЛР № 8:** `Closure_2`
- **Предметная область:** Задачи (Task Tracker), тип данных — `list[dict]`.
- **Обоснование формата входных данных:** выбран формат `.json`, так как каждая задача представляет собой запись с несколькими разнотипными полями (`title`, `priority`, `status`, `days_to_deadline`).

## 2. Таблица аргументов CLI

| Аргумент | Короткий | Тип | Обязательный | По умолчанию | Назначение |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `--input` | `-i` | `str` | Да | — | Путь к входному JSON-файлу со списком задач |
| `--output` | `-o` | `str` | Нет | `data/output.json` | Путь к выходному JSON-файлу |
| `--mode` | `-m` | `str` (`choices`) | Нет | `process` | Режим работы: `process`, `analyze` или `stats` |
| `--verbose` | `-v` | флаг | Нет | `False` | Подробный вывод шагов конвейера и декораторов |
| `--min-priority` | — | `int` | Нет | `None` | Фильтр по минимальному приоритету задачи |
| `--status` | — | `str` | Нет | `None` | Фильтр по статусу задачи (`open`, `in_progress`, `done`) |
| `--days-left` | — | `int` | Нет | `None` | Фильтр по максимальному числу дней до дедлайна |
| `--help` | `-h` | — | Нет | — | Вывод справки по аргументам |

## 3. История коммитов и ветвления (`git log --graph --oneline --all`)

```text
* 1ef5dd9 (HEAD -> main) docs: add comprehensive README with CLI reference and examples
*   ab54388 merge: integrate CLI application and sample data
|\  
| * 322bfe5 (feature/cli) chore: add sample input dataset and usage examples script
| * 4780e2a feat: add CLI interface with argparse, pathlib I/O and logging
|/  
* 82886c8 fix: place count_calls as outer decorator in test_decorators
* 9bf64ac fix: add src path setup to test modules for direct unittest discovery
*   ab00185 merge: integrate modular package and unit tests
|\  
| * 7ba6efc (feature/refactoring) test: add smoke unit tests for factories, decorators, board and pipeline
| * d666cb0 refactor: split LR8 code into modular taskscli package
|/  
* d269d7e chore: initialize project with gitignore, license and requirements
```

## 4. Результаты юнит-тестов (`python3 -m unittest discover tests -v`)

```text
test_board_filtering_and_history (test_analyzers.TestTaskBoard.test_board_filtering_and_history) ... ok
test_board_str_representation (test_analyzers.TestTaskBoard.test_board_str_representation) ... ok
test_count_and_log_calls (test_decorators.TestDecorators.test_count_and_log_calls) ... ok
test_retry_succeeds_after_failure (test_decorators.TestDecorators.test_retry_succeeds_after_failure) ... ok
test_empty_input (test_factories.TestFactories.test_empty_input) ... ok
test_priority_filter (test_factories.TestFactories.test_priority_filter) ... ok
test_status_and_deadline_filters (test_factories.TestFactories.test_status_and_deadline_filters) ... ok
test_pipeline_len_and_iter (test_pipeline.TestTaskPipeline.test_pipeline_len_and_iter) ... ok
test_pipeline_process (test_pipeline.TestTaskPipeline.test_pipeline_process) ... ok

----------------------------------------------------------------------
Ran 9 tests in 0.002s

OK
```

## 5. Проверка сценариев и кодов выхода

```text
$ python3 main.py -i data/input.json -o data/output.json --min-priority 3 -v; echo "Код выхода: $?"
+- PIPELINE EXECUTION (вход: 6 задач)
  [LOG] --> Вызов 'priority_filter(min=3)'(<list len=6>)
  [LOG] <-- Результат: <list len=4>
\-- [Шаг 1] priority_filter(min=3)       --> осталось: 4
[OK] Результат успешно сохранён в data/output.json
Код выхода: 0

$ python3 main.py -i data/missing.json; echo "Код выхода: $?"
[ERROR] Входной файл не найден: data/missing.json
Код выхода: 1

$ python3 main.py -i data/; echo "Код выхода: $?"
[ERROR] Указан путь к папке вместо файла: data
Код выхода: 1

$ python3 main.py -i data/empty.json; echo "Код выхода: $?"
[WARNING] Входной файл пуст: data/empty.json. Продолжаем работу с пустым списком.
[WARNING] Фильтры не заданы — возвращаю исходные данные без изменений.
[OK] Результат успешно сохранён в data/output.json
Код выхода: 0

$ python3 main.py -i data/broken.json; echo "Код выхода: $?"
[ERROR] Некорректный JSON в файле data/broken.json (строка 1): Expecting property name enclosed in double quotes
Код выхода: 3

$ python3 main.py -i data/input.json -o /root/out.json; echo "Код выхода: $?"
[WARNING] Фильтры не заданы — возвращаю исходные данные без изменений.
[ERROR] Нет прав на запись в файл: /root/out.json
Код выхода: 2
```

## 6. Пример журнала работы (`data/app.log`)

```text
[2026-12-20 21:38:36] [INFO] Результат сохранён в файл: data/output.json
[2026-12-20 21:38:36] [INFO] Работа утилиты завершена успешно (код 0)
[2026-12-20 21:38:36] [INFO] Запуск tasks-cli v1.0.0
[2026-12-20 21:38:36] [INFO] Разобранные аргументы: {'input': 'data/broken.json', 'output': 'data/output.json', 'mode': 'process', 'verbose': False, 'min_priority': None, 'status': None, 'days_left': None}
[2026-12-20 21:38:36] [ERROR] Некорректный JSON в файле data/broken.json (строка 1): Expecting property name enclosed in double quotes
[2026-12-20 21:38:36] [INFO] Запуск tasks-cli v1.0.0
[2026-12-20 21:38:36] [INFO] Разобранные аргументы: {'input': 'data/input.json', 'output': '/root/out.json', 'mode': 'process', 'verbose': False, 'min_priority': None, 'status': None, 'days_left': None}
[2026-12-20 21:38:36] [INFO] Загружен файл: data/input.json (6 записей)
[2026-12-20 21:38:36] [WARNING] Фильтры не заданы — возвращаю исходные данные без изменений.
[2026-12-20 21:38:36] [ERROR] Нет прав на запись в файл: /root/out.json
```
