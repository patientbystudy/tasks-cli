"""Дымовые тесты для класса-анализатора TaskBoard."""

import unittest

from taskscli.analyzers import TaskBoard
from taskscli.factories import create_priority_filter, create_status_filter


class TestTaskBoard(unittest.TestCase):
    """Проверка работы доски задач TaskBoard."""

    def setUp(self) -> None:
        self.tasks = [
            {"title": "Задача A", "priority": 5, "status": "open", "days_to_deadline": 1},
            {"title": "Задача B", "priority": 1, "status": "done", "days_to_deadline": 5},
        ]

    def test_board_filtering_and_history(self) -> None:
        board = TaskBoard(self.tasks)
        board(create_status_filter("open"))(create_priority_filter(4))
        self.assertEqual(len(board), 1)
        self.assertEqual(
            board.history(),
            ["status_filter('open')", "priority_filter(min=4)"],
        )

    def test_board_str_representation(self) -> None:
        board = TaskBoard(self.tasks)
        text = str(board)
        self.assertIn("TASK BOARD", text)
        self.assertIn("Задача A", text)


if __name__ == "__main__":
    unittest.main()
