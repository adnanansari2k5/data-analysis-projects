import csv
import tempfile
import unittest
from pathlib import Path
import analysis

class AttritionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = analysis.load_rows()

    def test_dataset_contract(self):
        self.assertEqual(len(self.rows), 600)
        self.assertEqual(len({row["employee_id"] for row in self.rows}), 600)
        self.assertEqual({row["attrition"] for row in self.rows}, {"Yes", "No"})

    def test_overall_attrition(self):
        leavers = sum(row["attrition"] == "Yes" for row in self.rows)
        self.assertEqual(leavers, 181)
        self.assertAlmostEqual(100 * leavers / len(self.rows), 30.1666667)

    def test_overtime_group_rates(self):
        result = {row["overtime"]: row for row in analysis.summarise(self.rows, "overtime")}
        self.assertEqual(result["Yes"]["employees"], 240)
        self.assertEqual(result["Yes"]["attrition_count"], 176)
        self.assertEqual(result["Yes"]["attrition_rate_pct"], 73.33)
        self.assertEqual(result["No"]["attrition_rate_pct"], 1.39)

    def test_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            summary = analysis.summarise(self.rows, "department")
            analysis.write_csv(summary, target / "summary.csv")
            analysis.write_svg(analysis.summarise(self.rows, "overtime"), target / "chart.svg")
            with (target / "summary.csv").open(newline="", encoding="utf-8") as file:
                self.assertEqual(len(list(csv.DictReader(file))), 4)
            self.assertIn("<svg", (target / "chart.svg").read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
