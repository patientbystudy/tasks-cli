"""Дымовые тесты для декораторов."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from taskscli.decorators import count_calls, log_calls, retry  # noqa: E402


class TestDecorators(unittest.TestCase):
    """Проверка корректности работы декораторов."""

    def test_count_and_log_calls(self) -> None:
        @count_calls
        @log_calls
        def sample(items: list[int]) -> list[int]:
            return [x * 2 for x in items]

        self.assertEqual(sample([1, 2]), [2, 4])
        self.assertEqual(sample([3]), [6])
        self.assertEqual(sample.call_count, 2)  # type: ignore[attr-defined]

    def test_retry_succeeds_after_failure(self) -> None:
        attempts = {"count": 0}

        @retry(times=3)
        def flaky() -> str:
            attempts["count"] += 1
            if attempts["count"] < 2:
                raise RuntimeError("temporary error")
            return "ok"

        self.assertEqual(flaky(), "ok")
        self.assertEqual(attempts["count"], 2)


if __name__ == "__main__":
    unittest.main()
