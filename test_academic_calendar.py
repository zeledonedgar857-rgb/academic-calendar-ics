import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from datetime import datetime, timezone

from academic_calendar import convert


class CalendarTests(unittest.TestCase):
    def test_date_is_eight_digits_for_early_years(self):
        result = convert(
            [{"titulo": "Examen", "materia": "Historia", "fecha": "0001-01-01"}],
            now=datetime(2026, 1, 1, tzinfo=timezone.utc),
        )
        self.assertIn("DTSTART;VALUE=DATE:00010101\r\n", result)
        self.assertIn("DTEND;VALUE=DATE:00010102\r\n", result)

    def test_carriage_returns_are_preserved_as_escaped_newlines(self):
        result = convert([
            {"titulo": "Parte 1\rParte 2", "materia": "A\r\nB", "fecha": "2027-02-10"}
        ])
        self.assertIn("SUMMARY:Parte 1\\nParte 2\r\n", result)
        self.assertIn("DESCRIPTION:A\\nB\r\n", result)

    def test_regular_date_and_escaping(self):
        result = convert([
            {"titulo": "Examen, final", "materia": "Ciencias; A", "fecha": "2027-02-10"}
        ])
        self.assertIn("DTSTART;VALUE=DATE:20270210\r\n", result)
        self.assertIn("SUMMARY:Examen\\, final\r\n", result)
        self.assertIn("DESCRIPTION:Ciencias\\; A\r\n", result)


    def test_utf8_lines_respect_octet_limit(self):
        result = convert([{"titulo": "Árbol 🌳 " * 30, "materia": "Ciencias", "fecha": "2027-02-10"}])
        lines = result.split("\r\n")
        self.assertTrue(all(len(line.encode("utf-8")) <= 75 for line in lines))
        unfolded = result.replace("\r\n ", "")
        self.assertIn("SUMMARY:" + ("Árbol 🌳 " * 30).strip(), unfolded)

    def test_cli_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output = root / "input.csv", root / "agenda.ics"
            source.write_text("titulo,materia,fecha\nExamen,Ciencias,2027-02-10\n", encoding="utf-8-sig")
            output.write_text("contenido previo", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("academic_calendar.py")), str(source), str(output)],
                capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(output.read_text(encoding="utf-8"), "contenido previo")

    def test_cli_invalid_date_does_not_create_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output = root / "input.csv", root / "agenda.ics"
            source.write_text("titulo,materia,fecha\nExamen,Ciencias,2027-02-30\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("academic_calendar.py")), str(source), str(output)],
                capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Fila 2", result.stderr)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
