"""Дымовые тесты для фабрик-замыканий."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from taskscli.factories import (  # noqa: E402
    create_deadline_filter,
    create_pipeline,
    create_priority_filter,
    create_status_filter,
)


class TestFactories(unittest.TestCase):
    """Проверка корректности работы фабрик фильтров."""

    def setUp(self) -> None:
        self.tasks = [
            {"title": "T1", "priority": 5, "status": "open", "days_to_deadline": 1},
            {"title": "T2", "priority": 2, "status": "done", "days_to_deadline": 7},
            {"title": "T3", "priority": 4, "status": "open", "days_to_deadline": 3},
        ]

    def test_priority_filter(self) -> None:
        filt = create_priority_filter(4)
        res = filt(self.tasks)
        self.assertEqual(len(res), 2)
        self.assertEqual([t["title"] for t in res], ["T1", "T3"])

    def test_status_and_deadline_filters(self) -> None:
        combined = create_pipeline([
            create_status_filter("open"),
            create_deadline_filter(2),
        ])
        res = combined(self.tasks)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["title"], "T1")

    def test_empty_input(self) -> None:
        self.assertEqual(create_priority_filter(3)([]), [])


if __name__ == "__main__":
    unittest.main()
