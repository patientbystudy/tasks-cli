"""Тесты для бонусного функционала CLI: экспорт в CSV и загрузка config.json."""

from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from taskscli.cli import main  # noqa: E402

class TestCliBonus(unittest.TestCase):
    """Проверка экспорта в CSV и применения файла конфигурации."""

    def test_csv_export_and_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp = Path(tmp_dir)
            in_file = tmp / "in.json"
            cfg_file = tmp / "cfg.json"
            out_file = tmp / "out.csv"

            in_file.write_text(
                '[{"title": "Task 1", "priority": 5, "status": "open", "days_to_deadline": 1},'
                ' {"title": "Task 2", "priority": 1, "status": "done", "days_to_deadline": 9}]',
                encoding="utf-8",
            )
            cfg_file.write_text(
                '{"min_priority": 4, "status": "open", "format": "csv"}',
                encoding="utf-8",
            )

            exit_code = main([
                "-i", str(in_file),
                "-c", str(cfg_file),
                "-o", str(out_file),
            ])
            self.assertEqual(exit_code, 0)
            csv_text = out_file.read_text(encoding="utf-8")
            self.assertIn("title,priority,status,days_to_deadline", csv_text)
            self.assertIn("Task 1", csv_text)
            self.assertNotIn("Task 2", csv_text)

if __name__ == "__main__":
    unittest.main()
