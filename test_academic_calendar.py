import unittest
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


if __name__ == "__main__":
    unittest.main()
