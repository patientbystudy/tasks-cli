"""Модуль конвейера последовательной обработки задач TaskPipeline."""

from typing import Any, Callable, Iterator

Task = dict[str, Any]
TaskFilter = Callable[[list[Task]], list[Task]]


class TaskPipeline:
    """Конвейер, последовательно пропускающий список задач через набор фильтров."""

    def __init__(self, filters: list[TaskFilter]) -> None:
        """Сохраняет список фильтров конвейера."""
        self._filters: list[TaskFilter] = list(filters)

    def process(self, tasks: list[Task], verbose: bool = True) -> list[Task]:
        """Применяет фильтры по очереди; при verbose=True печатает каждый шаг."""
        current_data = tasks
        if verbose:
            print(f"+- PIPELINE EXECUTION (вход: {len(tasks)} задач)")

        for idx, filter_func in enumerate(self._filters):
            is_last = idx == len(self._filters) - 1
            branch = "\\--" if is_last else "|--"
            current_data = filter_func(current_data)
            if verbose:
                print(
                    f"{branch} [Шаг {idx + 1}] "
                    f"{filter_func.__name__:<28} --> осталось: {len(current_data)}"
                )

        return current_data

    def __len__(self) -> int:
        """Возвращает количество фильтров в конвейере."""
        return len(self._filters)

    def __iter__(self) -> Iterator[TaskFilter]:
        """Позволяет итерироваться по фильтрам конвейера."""
        return iter(self._filters)
