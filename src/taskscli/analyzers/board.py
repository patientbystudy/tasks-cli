"""Модуль класса-анализатора доски задач TaskBoard."""

from typing import Any, Callable

Task = dict[str, Any]
TaskFilter = Callable[[list[Task]], list[Task]]


class TaskBoard:
    """Хранит список задач, применяет к ним фильтры и ведёт историю операций."""

    def __init__(self, initial_tasks: list[Task]) -> None:
        """Инициализирует доску копией переданного списка задач."""
        self._tasks: list[Task] = list(initial_tasks)
        self._history: list[str] = []

    def __call__(self, filter_func: TaskFilter) -> "TaskBoard":
        """Применяет фильтр к текущим задачам и записывает имя операции в историю."""
        self._tasks = filter_func(self._tasks)
        self._history.append(filter_func.__name__)
        return self

    def __len__(self) -> int:
        """Возвращает текущее количество задач на доске."""
        return len(self._tasks)

    def __str__(self) -> str:
        """Возвращает форматированное табличное представление первых 3 задач."""
        width = 64
        preview_count = 3
        preview_items = self._tasks[:preview_count]

        lines = [
            f"+- TASK BOARD {'-' * (width - 15)}+",
            f"| Активных задач: {len(self._tasks):<44} |",
            f"+{'-' * (width - 2)}+",
        ]

        if preview_items:
            for task in preview_items:
                status = f"[{str(task.get('status', 'n/a')).upper()}]"
                prio = f"P{task.get('priority', 0)}"
                title = str(task.get("title", "Без названия"))
                row_text = f"{status:<6} {prio:<3} | {title}"
                if len(row_text) > width - 4:
                    row_text = row_text[: width - 7] + "..."
                lines.append(f"| {row_text:<{width - 4}} |")
        else:
            lines.append(f"| {'[ Список задач пуст ]':<{width - 4}} |")

        if len(self._tasks) > preview_count:
            more = f"... и ещё задач: {len(self._tasks) - preview_count}"
            lines.append(f"| {more:<{width - 4}} |")

        lines.append(f"+{'-' * (width - 2)}+")
        return "\n".join(lines)

    @property
    def tasks(self) -> list[Task]:
        """Возвращает текущий список задач."""
        return list(self._tasks)

    def history(self) -> list[str]:
        """Возвращает список названий применённых фильтров."""
        return list(self._history)
