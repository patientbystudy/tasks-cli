"""Подпакет фабрик-замыканий для фильтрации задач."""

from .filters import (
    create_deadline_filter,
    create_pipeline,
    create_priority_filter,
    create_status_filter,
)

__all__ = [
    "create_priority_filter",
    "create_status_filter",
    "create_deadline_filter",
    "create_pipeline",
]
