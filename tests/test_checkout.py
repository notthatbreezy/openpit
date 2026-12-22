import csv
import json
import tempfile
import unittest
from pathlib import Path

from openpit.checkout import COLUMNS, PANELS, generate


class CheckoutTests(unittest.TestCase):
    def test_checklist_is_blank_and_preserves_existing_results(self):
        mapping = {p: {} for p in PANELS}
        mapping["UFC"]["LIGHT"] = {
            "control_type": "led", "inputs": [], "description": "Lamp"}
        mapping["CDU"]["TEST"] = {
            "control_type": "selector", "inputs": [{}], "outputs": [{"max_value": 2}],
            "description": "+/- switch"}
        with tempfile.TemporaryDirectory() as d:
            source = Path(d) / "test.json"
            source.write_text(json.dumps(mapping))
            out = Path(d) / "local/sheet.csv"
            self.assertEqual(generate(source, out), 2)
            with out.open(encoding="utf-8-sig", newline="") as f:
                header, lamp, switch = csv.reader(f)
            self.assertEqual(header, list(COLUMNS))
            self.assertEqual(lamp[4], "Readback")
            self.assertEqual(switch[3], "'+/- switch")
            self.assertIn("center", switch[5])
            self.assertEqual(switch[7:10], ["Untested"] * 3)
            out.write_text("filled results")
            with self.assertRaises(FileExistsError):
                generate(source, out)
            self.assertEqual(out.read_text(), "filled results")

    def test_missing_panel_does_not_create_incomplete_sheet(self):
        with tempfile.TemporaryDirectory() as d:
            source = Path(d) / "test.json"
            source.write_text("{}")
            out = Path(d) / "result.csv"
            with self.assertRaises(KeyError):
                generate(source, out)
            self.assertFalse(out.exists())
