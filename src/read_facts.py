"""Validate one CSV snapshot with P02 and stream typed records to SWI."""
import contextlib
import csv
import io
import json
import sys
from pathlib import Path

if __package__:
    from .validate_dataset import INVENTORY, RANGES, validate
else:  # SWI-Prolog executes this file directly.
    from validate_dataset import INVENTORY, RANGES, validate


def read_facts(path):
    data = io.StringIO(path.read_text(encoding="utf-8-sig"), newline="")
    with contextlib.redirect_stdout(io.StringIO()) as report:
        if validate(data):
            raise ValueError(report.getvalue().strip())
    data.seek(0)
    rows = list(csv.DictReader(data, strict=True))
    if {row["laptop_id"] for row in rows} != INVENTORY:
        raise ValueError("Expected SYN-001..SYN-024")
    for row in rows:
        for name in ("ram_gb", "ssd_gb", *RANGES):
            value = row[name]
            if name in ("weight_kg", "battery_hours"):
                row[name] = float(value)
            else:
                row[name] = int(value.lstrip("0") or "0")
    return rows


if __name__ == "__main__":
    try:
        result = read_facts(Path(sys.argv[1]))
    except (OSError, ValueError, csv.Error) as exc:
        print(json.dumps({"error": str(exc)}))
        sys.exit(1)
    print(json.dumps(result))
