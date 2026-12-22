"""Create a local, fillable hardware checkout sheet. Never contacts DCS."""
import argparse
import csv
import json
from pathlib import Path

from .bios import DEFAULT_MAP

PANELS = {
    "UFC": "M2-C",
    "NMSP": "M3-B",
    "HSI": "M4-B",
    "Left MFCD": "M5-B",
    "Right MFCD": "M5-C",
    "CDU": "M6-B",
    "CDU Display": "M6-B",
}
COLUMNS = ("Task", "Panel", "Identifier", "Description", "Direction", "Exercise",
           "Connector / pin", "Bench", "In sim", "Installed", "Notes / evidence")


def exercise(control):
    kind = control["control_type"]
    if control.get("inputs"):
        if kind == "variable_step_dial":
            return "Both directions, slow and fast, wrap through north"
        if control["outputs"][0].get("max_value") == 2:
            return "Both extremes and center, verify return or maintained position"
        return "Both states, check press and release or switch positions"
    if kind == "led":
        return "Lamp on and off, compare to aircraft"
    if kind == "display":
        return "Compare full row, spacing, change and clear"
    return "Compare reference values, motion and invalid indication as applicable"


def cell(value):
    # Keep data from a user-supplied map literal when opened in a spreadsheet.
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


def inventory(mapping):
    for name, task in PANELS.items():
        for key, control in sorted(mapping[name].items()):
            direction = "Input" if control.get("inputs") else "Readback"
            yield [task, name, cell(key), cell(control["description"]), direction,
                   exercise(control), "", "Untested", "Untested", "Untested", ""]


def generate(source, destination):
    mapping = json.loads(source.read_text(encoding="utf-8-sig"))
    rows = list(inventory(mapping))
    destination.parent.mkdir(exist_ok=True, parents=True)
    with destination.open("x", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(COLUMNS)
        writer.writerows(rows)
    return len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mapping", type=Path, default=DEFAULT_MAP, help="DCS-BIOS A-10C.json")
    parser.add_argument("--out", type=Path, default=Path("local/checkout.csv"))
    args = parser.parse_args()
    try:
        count = generate(args.mapping, args.out)
    except FileExistsError:
        parser.error("Output already exists. Use --out with a new name to keep your results.")
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
        parser.error(f"Check A-10C.json and the destination: {exc}")
    print(f"Created {args.out} with {count} untested rows. See docs/hardware.md.")


if __name__ == "__main__":
    main()
