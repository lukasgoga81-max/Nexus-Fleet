"""Canonical units for document and field measurements."""
from decimal import Decimal
import json
from pathlib import Path
import re

SPECS = json.loads(Path(__file__).with_name("parameters.json").read_text(encoding="utf-8"))
UNITS = {"kg": ("kg", 1), "t": ("kg", 1000), "mm": ("mm", 1),
         "cm": ("mm", 10), "m": ("mm", 1000), "n": ("N", 1),
         "kn": ("N", 1000), "dan": ("N", 10)}


def normalize(parameter, value, unit, decimal="."):
    target, scale = UNITS.get(unit.lower().strip(), (None, None))
    if not target or SPECS.get(parameter, {}).get("unit") != target:
        raise ValueError(f"Invalid parameter or unit: {parameter} {unit}")
    if decimal not in (".", ","):
        raise ValueError("Invalid decimal separator")
    group = "," if decimal == "." else "."
    raw = " ".join(str(value).split())
    if not re.fullmatch(rf"-?(?:[0-9]+|[0-9]{{1,3}}(?:[ {group}][0-9]{{3}})+)(?:{re.escape(decimal)}[0-9]+)?", raw):
        raise ValueError(f"Invalid number: {raw}")
    number = Decimal(raw.replace(" ", "").replace(group, "").replace(decimal, ".")) * scale
    if number <= 0 and not parameter.startswith("center_of_gravity_"):
        raise ValueError("Positive value required")
    if abs(number) > Decimal("1e12") or (number and abs(number) < Decimal("1e-9")):
        raise ValueError("Out of numeric storage range")
    return float(number), target
