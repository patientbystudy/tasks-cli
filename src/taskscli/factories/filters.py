"""Фабрики фильтров и конвейерных функций для обработки списка задач."""

from typing import Any, Callable

Task = dict[str, Any]
TaskFilter = Callable[[list[Task]], list[Task]]


def create_priority_filter(min_priority: int) -> TaskFilter:
    """Возвращает фильтр, оставляющий задачи с приоритетом >= min_priority."""

    def priority_filter(tasks: list[Task]) -> list[Task]:
        return [
            task for task in tasks
            if task.get("priority", 0) >= min_priority
        ]

    priority_filter.__name__ = f"priority_filter(min={min_priority})"
    return priority_filter


def create_status_filter(status: str) -> TaskFilter:
    """Возвращает фильтр, оставляющий задачи только с указанным статусом."""

    def status_filter(tasks: list[Task]) -> list[Task]:
        return [task for task in tasks if task.get("status") == status]

    status_filter.__name__ = f"status_filter('{status}')"
    return status_filter


def create_deadline_filter(days_left: int) -> TaskFilter:
    """Возвращает фильтр, оставляющий задачи со сроком <= days_left дней."""

    def deadline_filter(tasks: list[Task]) -> list[Task]:
        return [
            task for task in tasks
            if task.get("days_to_deadline", 999) <= days_left
        ]

    deadline_filter.__name__ = f"deadline_filter(days<={days_left})"
    return deadline_filter


def create_pipeline(filters: list[TaskFilter]) -> TaskFilter:
    """Объединяет список фильтров в единую функцию последовательной обработки."""

    def pipeline(tasks: list[Task]) -> list[Task]:
        current_tasks = tasks
        for filter_func in filters:
            current_tasks = filter_func(current_tasks)
        return current_tasks

    pipeline.__name__ = "combined_pipeline"
    return pipeline
