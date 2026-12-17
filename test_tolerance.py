import json
from decimal import Decimal as D
from pathlib import Path
import subprocess
import sys
import unittest

from tolerance import TABLE, limits, from_marking


class ToleranceTests(unittest.TestCase):
    def test_chart(self):
        expected = {"B": ("9.9", "10.1"), "C": ("9.75", "10.25"),
                    "D": ("9.5", "10.5"), "F": ("9.9", "10.1"),
                    "G": ("9.8", "10.2"), "J": ("9.5", "10.5"),
                    "K": ("9", "11"), "M": ("8", "12"), "Z": ("8", "18")}
        self.assertEqual(set(expected), set(TABLE))
        for letter, (low, high) in expected.items():
            with self.subTest(letter=letter):
                self.assertEqual(limits(10, "pF", letter), (D(low), D(high)))
                self.assertEqual(TABLE[letter]["unit"], "pF" if letter in "BCD" else "%")

    def test_absolute_offset(self):
        self.assertEqual(limits("0.0047", "nF", "C"), (D("0.00445"), D("0.00495")))
        self.assertEqual(limits("0.1", "pF", "D"), (0, D("0.6")))
        self.assertEqual(limits(1, "uF", "B"), (D("0.9999999"), D("1.0000001")))

    def test_percent_and_asymmetry(self):
        for unit in ["pF", "nF", "uF", "µF", "μF"]:
            self.assertEqual(limits(100, unit, "z"), (80, 180))
            self.assertEqual(limits("2.2", unit, "J"), (D("2.09"), D("2.31")))

    def test_markings(self):
        self.assertEqual(from_marking(" 104k "), (100000, 90000, 110000))
        self.assertEqual(from_marking("1002F"), (10000, 9900, 10100))
        self.assertEqual(from_marking("479C"), (D("4.7"), D("4.45"), D("4.95")))
        self.assertEqual(from_marking("108D"), (D("0.1"), 0, D("0.6")))

    def test_bad_input(self):
        for bad in ["", "104", "104V", "104JK", "000K", "10001J", "10K", "X7R"]:
            with self.assertRaises(ValueError):
                from_marking(bad)
        for bad in [0, -1, "NaN", "inf", None, "bad", "1e99"]:
            with self.assertRaises(ValueError):
                limits(bad, "pF", "K")
        for unit, letter in [("mF", "J"), ("uF", "Y"), ("pF", "")]:
            with self.assertRaises(ValueError):
                limits(1, unit, letter)

    def test_cli(self):
        command = [sys.executable, str(Path(__file__).with_name("tolerance.py"))]
        raw = subprocess.check_output(command + ["--json", "100", "nF", "Z"], text=True)
        self.assertEqual(json.loads(raw), {"nominal": "100", "unit": "nF", "code": "Z",
                                           "minimum": "80", "maximum": "180"})
        result = subprocess.run(command + ["104"], capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn(b"Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
