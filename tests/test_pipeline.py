"""Дымовые тесты для конвейера TaskPipeline."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from taskscli.factories import (  # noqa: E402
    create_deadline_filter,
    create_priority_filter,
)
from taskscli.pipeline import TaskPipeline  # noqa: E402


class TestTaskPipeline(unittest.TestCase):
    """Проверка работы конвейера TaskPipeline."""

    def setUp(self) -> None:
        self.tasks = [
            {"title": "A", "priority": 5, "status": "open", "days_to_deadline": 1},
            {"title": "B", "priority": 5, "status": "open", "days_to_deadline": 6},
            {"title": "C", "priority": 2, "status": "open", "days_to_deadline": 1},
        ]

    def test_pipeline_len_and_iter(self) -> None:
        filters = [create_priority_filter(4), create_deadline_filter(2)]
        pipe = TaskPipeline(filters)
        self.assertEqual(len(pipe), 2)
        self.assertEqual(list(pipe), filters)

    def test_pipeline_process(self) -> None:
        pipe = TaskPipeline([create_priority_filter(4), create_deadline_filter(2)])
        result = pipe.process(self.tasks, verbose=False)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["title"], "A")


if __name__ == "__main__":
    unittest.main()
