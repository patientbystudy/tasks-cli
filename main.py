"""Точка входа CLI-утилиты tasks-cli для обработки и анализа задач."""

import argparse
from datetime import datetime
import json
from pathlib import Path
import sys
from typing import Any

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from taskscli import TaskBoard, TaskPipeline, __version__  # noqa: E402
from taskscli.decorators import log_calls  # noqa: E402
from taskscli.factories import (  # noqa: E402
    create_deadline_filter,
    create_priority_filter,
    create_status_filter,
)

Task = dict[str, Any]
LOG_PATH = Path("data") / "app.log"


class InputFileError(Exception):
    """Ошибка доступа или существования входного файла (код выхода 1)."""


class OutputWriteError(Exception):
    """Ошибка записи выходного файла (код выхода 2)."""


class InvalidFormatError(Exception):
    """Ошибка формата или структуры JSON-файла (код выхода 3)."""


def write_log(level: str, message: str, log_path: Path = LOG_PATH) -> None:
    """Дописывает строку журнала в формате [YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] [{level}] {message}\n"
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as log_file:
            log_file.write(line)
    except OSError:
        pass


def load_data(input_path: Path) -> list[Task]:
    """Читает и валидирует JSON-список задач из входного файла."""
    if not input_path.exists():
        raise InputFileError(f"Входной файл не найден: {input_path}")
    if input_path.is_dir():
        raise InputFileError(f"Указан путь к папке вместо файла: {input_path}")

    try:
        raw_text = input_path.read_text(encoding="utf-8")
    except PermissionError as exc:
        raise InputFileError(f"Нет прав на чтение файла: {input_path}") from exc
    except OSError as exc:
        raise InputFileError(f"Ошибка чтения файла {input_path}: {exc}") from exc

    if not raw_text.strip():
        msg = f"Входной файл пуст: {input_path}. Продолжаем работу с пустым списком."
        print(f"[WARNING] {msg}")
        write_log("WARNING", msg)
        return []

    try:
        parsed = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise InvalidFormatError(
            f"Некорректный JSON в файле {input_path} (строка {exc.lineno}): {exc.msg}"
        ) from exc

    if not isinstance(parsed, list) or not all(isinstance(item, dict) for item in parsed):
        raise InvalidFormatError(
            f"Неверная структура данных в {input_path}: ожидается список объектов (list[dict])."
        )

    return parsed


def save_data(output_path: Path, payload: Any) -> None:
    """Создаёт родительскую директорию при необходимости и записывает JSON в файл."""
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        serialized = json.dumps(payload, ensure_ascii=False, indent=2)
        output_path.write_text(serialized + "\n", encoding="utf-8")
    except PermissionError as exc:
        raise OutputWriteError(f"Нет прав на запись в файл: {output_path}") from exc
    except OSError as exc:
        raise OutputWriteError(f"Не удалось записать файл {output_path}: {exc}") from exc


def build_filters(args: argparse.Namespace) -> list[Any]:
    """Собирает список замыканий-фильтров на основе аргументов командной строки."""
    filters = []
    if args.min_priority is not None:
        filters.append(create_priority_filter(args.min_priority))
    if args.status is not None:
        filters.append(create_status_filter(args.status))
    if args.days_left is not None:
        filters.append(create_deadline_filter(args.days_left))

    if args.verbose:
        filters = [log_calls(f) for f in filters]

    return filters


def mode_process(data: list[Task], args: argparse.Namespace) -> list[Task]:
    """Режим process: прогоняет задачи через TaskPipeline и логирует шаги."""
    filters = build_filters(args)
    if not filters:
        msg = "Фильтры не заданы — возвращаю исходные данные без изменений."
        print(f"[WARNING] {msg}")
        write_log("WARNING", msg)
        return data

    pipeline = TaskPipeline(filters)
    result = pipeline.process(data, verbose=args.verbose)
    write_log(
        "INFO",
        f"Применено фильтров: {len(pipeline)}; задач после конвейера: {len(result)}",
    )
    return result


def mode_analyze(data: list[Task], args: argparse.Namespace) -> list[Task]:
    """Режим analyze: применяет фильтры через TaskBoard, выводит доску и историю."""
    filters = build_filters(args)
    board = TaskBoard(data)

    if not filters:
        msg = "Фильтры не заданы — анализирую исходный набор задач."
        print(f"[WARNING] {msg}")
        write_log("WARNING", msg)
    else:
        for filt in filters:
            board(filt)
            write_log(
                "INFO",
                f"Применён фильтр {filt.__name__}; осталось задач: {len(board)}",
            )

    print(board)
    print(f"Количество задач: {len(board)}")
    history_str = " -> ".join(board.history()) if board.history() else "нет операций"
    print(f"История операций: {history_str}")
    return board.tasks


def mode_stats(data: list[Task]) -> dict[str, Any]:
    """Режим stats: вычисляет и выводит сводную статистику по задачам."""
    board = TaskBoard(data)
    total = len(board)

    if total == 0:
        stats_summary: dict[str, Any] = {
            "total_tasks": 0,
            "priority_range": None,
            "unique_statuses": [],
            "avg_days_to_deadline": None,
        }
    else:
        priorities = [int(t.get("priority", 0)) for t in data]
        deadlines = [int(t.get("days_to_deadline", 0)) for t in data]
        statuses = sorted({str(t.get("status", "unknown")) for t in data})
        stats_summary = {
            "total_tasks": total,
            "priority_range": f"{min(priorities)}..{max(priorities)}",
            "unique_statuses": statuses,
            "avg_days_to_deadline": round(sum(deadlines) / total, 2),
        }

    print("=== Сводная статистика задач ===")
    print(f"Всего задач             : {stats_summary['total_tasks']}")
    print(f"Диапазон приоритетов    : {stats_summary['priority_range']}")
    print(f"Уникальные статусы      : {', '.join(stats_summary['unique_statuses']) or 'нет'}")
    print(f"Средний срок до дедлайна: {stats_summary['avg_days_to_deadline']}")
    write_log("INFO", f"Рассчитана статистика по {total} задачам")
    return stats_summary


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    examples = (
        "Примеры использования:\n"
        "  python3 main.py -i data/input.json --min-priority 3 --status open -v\n"
        "  python3 main.py -i data/input.json -o data/output.json --days-left 3\n"
        "  python3 main.py -i data/input.json --mode analyze --status open\n"
        "  python3 main.py -i data/input.json --mode stats\n"
    )
    parser = argparse.ArgumentParser(
        prog="tasks-cli",
        description="CLI-утилита для фильтрации, анализа и статистики задач (вариант Closure_2).",
        epilog=examples,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        type=str,
        help="Путь к входному JSON-файлу со списком задач (обязательный).",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="data/output.json",
        type=str,
        help="Путь к выходному JSON-файлу (по умолчанию: data/output.json).",
    )
    parser.add_argument(
        "-m",
        "--mode",
        choices=["process", "analyze", "stats"],
        default="process",
        help="Режим работы утилиты: process, analyze или stats (по умолчанию: process).",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Включить подробный вывод шагов конвейера и декораторов логирования.",
    )
    parser.add_argument(
        "--min-priority",
        type=int,
        default=None,
        help="Фильтр: минимальный приоритет задачи (целое число, например 3).",
    )
    parser.add_argument(
        "--status",
        type=str,
        default=None,
        help="Фильтр: статус задачи (например: open, in_progress, done).",
    )
    parser.add_argument(
        "--days-left",
        type=int,
        default=None,
        help="Фильтр: максимум дней до дедлайна (целое число, например 3).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Главная функция приложения. Возвращает код завершения процесса."""
    args = parse_args(argv)
    write_log("INFO", f"Запуск tasks-cli v{__version__}")
    write_log("INFO", f"Разобранные аргументы: {vars(args)}")

    input_path = Path(args.input)
    output_path = Path(args.output)

    try:
        tasks = load_data(input_path)
        write_log("INFO", f"Загружен файл: {input_path} ({len(tasks)} записей)")

        if args.mode == "process":
            result: Any = mode_process(tasks, args)
        elif args.mode == "analyze":
            result = mode_analyze(tasks, args)
        else:
            result = mode_stats(tasks)

        save_data(output_path, result)
        write_log("INFO", f"Результат сохранён в файл: {output_path}")
        print(f"[OK] Результат успешно сохранён в {output_path}")
        write_log("INFO", "Работа утилиты завершена успешно (код 0)")
        return 0

    except InputFileError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 1
    except OutputWriteError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 2
    except InvalidFormatError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 3


if __name__ == "__main__":
    sys.exit(main())
