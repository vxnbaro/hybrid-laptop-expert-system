"""Kiểm tra CSV demo P02 ở chế độ chỉ đọc. Dùng '-' để kiểm tra stdin."""
import argparse
import csv
import re
import sys
from decimal import Decimal
from pathlib import Path

DEFAULT = Path(__file__).resolve().parents[1] / "data" / "laptops.csv"
PROFILES = {
    ("SimC2", "SimI2"): 25,
    ("SimC4", "SimI4"): 45,
    ("SimC6", "SimI6"): 60,
    ("SimC8", "SimI8"): 70,
    ("SimC6", "SimD4"): 76,
    ("SimC8", "SimD6"): 86,
    ("SimC8", "SimD8"): 96,
}
CHOICES = {
    "data_origin": {"SYNTHETIC"},
    "cpu": {cpu for cpu, _ in PROFILES},
    "gpu": {gpu for _, gpu in PROFILES},
    "gpu_type": {"integrated", "dedicated"},
    "ram_gb": {"4", "8", "16", "32"},
    "ssd_gb": {"256", "512", "1024", "2048"},
}
RANGES = {
    "price_vnd": (int, 5_000_000, 40_000_000),
    "srgb_pct": (int, 50, 100),
    "weight_kg": (float, 0.9, 3),
    "battery_hours": (float, 2, 16),
    "performance": (int, 0, 100),
}
FIELDS = {"laptop_id", "model", *CHOICES, *RANGES}
# P03 and P05 require a full snapshot. The P02 CLI also validates subsets.
INVENTORY = frozenset(f"SYN-{i:03d}" for i in range(1, 25))


def check_row(row, seen):
    for field, value in row.items():
        if not value.strip():
            yield field, "missing"
        elif value != value.strip() or not value.isprintable():
            yield field, "invalid whitespace"
        elif field in CHOICES and value not in CHOICES[field]:
            yield field, "invalid category"
        elif field in RANGES:
            kind, low, high = RANGES[field]
            pattern = r"[0-9]+" if kind is int else r"[0-9]+(?:\.[0-9]+)?"
            if not re.fullmatch(pattern, value):
                yield field, "invalid number"
                continue
            number = Decimal(value)
            if not Decimal(str(low)) <= number <= Decimal(str(high)):
                yield field, f"outside [{low}, {high}]"
            elif kind is float and Decimal(str(float(number))) != number:
                # Preserve the decimal value across conversion, including at user limits.
                yield field, "loses precision as float"

    key = row["laptop_id"]
    if not re.fullmatch(r"SYN-[0-9]{3}", key) or key == "SYN-000":
        yield "laptop_id", "expected SYN-001..SYN-999"
    elif key in seen:
        yield "laptop_id", "duplicate"
    seen.add(key)

    score = PROFILES.get((row["cpu"], row["gpu"]))
    if score is None:
        yield "cpu/gpu", "unknown pair"
    elif row["performance"] != str(score):
        yield "performance", f"expected {score} for CPU/GPU"
    if row["gpu"] in CHOICES["gpu"]:
        expected = "dedicated" if row["gpu"].startswith("SimD") else "integrated"
        if row["gpu_type"] != expected:
            yield "gpu_type", f"expected {expected}"


def validate(stream):
    reader = csv.reader(stream, strict=True)
    header = next(reader, [])
    if len(header) != len(FIELDS) or set(header) != FIELDS:
        missing = sorted(FIELDS.difference(header))
        extra = sorted(set(header).difference(FIELDS))
        duplicates = sorted({name for name in header if header.count(name) > 1})
        print(f"header: missing={missing} extra={extra} duplicates={duplicates}")
        return 1

    seen = set()
    issues = count = 0
    try:
        for values in reader:
            count += 1
            if len(values) != len(header):
                print(f"line {reader.line_num} columns: {len(values)} expected {len(header)}")
                issues += 1
                continue
            row = dict(zip(header, values))
            for field, error in check_row(row, seen):
                print(f"line {reader.line_num} {row['laptop_id']} {field}: {error}")
                issues += 1
    except csv.Error as exc:
        print(f"line {reader.line_num} CSV: {exc}")
        return 1
    if not count:
        print("rows: empty dataset")
        return 1
    print(f"rows={count} issues={issues}")
    return int(issues > 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=str(DEFAULT))
    args = parser.parse_args()
    try:
        if args.path == "-":
            return validate(sys.stdin)
        with open(args.path, encoding="utf-8-sig", newline="") as stream:
            return validate(stream)
    except (UnicodeError, csv.Error) as exc:
        print(f"CSV: {exc}")
        return 1
    except OSError as exc:
        print(f"file: {exc}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
