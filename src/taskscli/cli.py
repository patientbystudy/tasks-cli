"""Модуль CLI-интерфейса tasks-cli с поддержкой JSON/CSV и config.json."""

import argparse
import csv
from datetime import datetime
import json
from pathlib import Path
import sys
from typing import Any

from taskscli import TaskBoard, TaskPipeline, __version__
from taskscli.decorators import log_calls
from taskscli.factories import (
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

def load_config(config_path: Path) -> dict[str, Any]:
    """Читает параметры по умолчанию из JSON-файла конфигурации."""
    if not config_path.exists():
        raise InputFileError(f"Файл конфигурации не найден: {config_path}")
    if config_path.is_dir():
        raise InputFileError(f"Указан путь к папке вместо конфига: {config_path}")
    try:
        raw_text = config_path.read_text(encoding="utf-8")
        parsed = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise InvalidFormatError(
            f"Некорректный JSON в конфиге {config_path}: {exc.msg}"
        ) from exc
    except OSError as exc:
        raise InputFileError(f"Ошибка чтения конфига {config_path}: {exc}") from exc

    if not isinstance(parsed, dict):
        raise InvalidFormatError(
            f"Конфиг {config_path} должен содержать JSON-объект (словарь)."
        )
    return parsed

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

def save_data(output_path: Path, payload: Any, fmt: str = "json") -> None:
    """Сохраняет результат в JSON или CSV с созданием родительских папок."""
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        if fmt == "csv":
            rows = [payload] if isinstance(payload, dict) else list(payload)
            if not rows:
                output_path.write_text("", encoding="utf-8")
                return
            fieldnames = list(rows[0].keys())
            with output_path.open("w", encoding="utf-8", newline="") as csv_file:
                writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
        else:
            serialized = json.dumps(payload, ensure_ascii=False, indent=2)
            output_path.write_text(serialized + "\n", encoding="utf-8")
    except PermissionError as exc:
        raise OutputWriteError(f"Нет прав на запись в файл: {output_path}") from exc
    except OSError as exc:
        raise OutputWriteError(f"Не удалось записать файл {output_path}: {exc}") from exc

def build_filters(args: argparse.Namespace) -> list[Any]:
    """Собирает список замыканий-фильтров на основе итоговых параметров."""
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
        "  tasks-cli -i data/input.json --min-priority 3 --status open -v\n"
        "  tasks-cli -i data/input.json -o data/output.csv --format csv --days-left 3\n"
        "  tasks-cli -i data/input.json --config config.json\n"
    )
    parser = argparse.ArgumentParser(
        prog="tasks-cli",
        description="CLI-утилита для фильтрации, анализа и статистики задач (вариант Closure_2).",
        epilog=examples,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("-i", "--input", required=True, type=str, help="Путь к входному JSON-файлу.")
    parser.add_argument("-o", "--output", default=None, type=str, help="Путь к выходному файлу.")
    parser.add_argument(
        "-m", "--mode", choices=["process", "analyze", "stats"], default=None,
        help="Режим работы: process, analyze или stats (по умолчанию: process).",
    )
    parser.add_argument(
        "-f", "--format", choices=["json", "csv"], default=None,
        help="Формат выходного файла: json или csv (по умолчанию: json).",
    )
    parser.add_argument("-c", "--config", default=None, type=str, help="Путь к JSON-файлу конфигурации.")
    parser.add_argument("-v", "--verbose", action="store_true", help="Подробный вывод шагов и логов.")
    parser.add_argument("--min-priority", type=int, default=None, help="Минимальный приоритет задачи.")
    parser.add_argument("--status", type=str, default=None, help="Статус задачи (open, in_progress, done).")
    parser.add_argument("--days-left", type=int, default=None, help="Максимум дней до дедлайна.")
    return parser.parse_args(argv)

def apply_config(args: argparse.Namespace, cfg: dict[str, Any]) -> None:
    """Подставляет значения из config.json для не указанных в CLI аргументов."""
    if args.mode is None:
        args.mode = cfg.get("mode", "process")
    if args.format is None:
        args.format = cfg.get("format", "json")
    if args.output is None:
        args.output = cfg.get("output", f"data/output.{args.format}")
    if args.min_priority is None and "min_priority" in cfg:
        args.min_priority = cfg["min_priority"]
    if args.status is None and "status" in cfg:
        args.status = cfg["status"]
    if args.days_left is None and "days_left" in cfg:
        args.days_left = cfg["days_left"]
    if not args.verbose and cfg.get("verbose"):
        args.verbose = True

def main(argv: list[str] | None = None) -> int:
    """Главная точка входа CLI-приложения."""
    args = parse_args(argv)
    write_log("INFO", f"Запуск tasks-cli v{__version__}")

    try:
        cfg = load_config(Path(args.config)) if args.config else {}
        apply_config(args, cfg)
        write_log("INFO", f"Итоговые параметры: {vars(args)}")

        input_path = Path(args.input)
        output_path = Path(args.output)

        tasks = load_data(input_path)
        write_log("INFO", f"Загружен файл: {input_path} ({len(tasks)} записей)")

        if args.mode == "process":
            result: Any = mode_process(tasks, args)
        elif args.mode == "analyze":
            result = mode_analyze(tasks, args)
        else:
            result = mode_stats(tasks)

        save_data(output_path, result, fmt=args.format)
        write_log("INFO", f"Результат сохранён в {output_path} (формат: {args.format})")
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
