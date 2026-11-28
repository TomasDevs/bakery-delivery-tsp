"""Ukládání výsledků do složky output/ a formátování pro výpis."""

from __future__ import annotations

import csv
import json
from collections.abc import Sequence
from pathlib import Path

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"


def save_csv(name: str, header: Sequence[str], rows: Sequence[Sequence[object]]) -> Path:
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / name
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    return path


def km(meters: int) -> str:
    """Metry na kilometry s desetinnou čárkou, např. 46643 -> '46,64 km'."""
    return f"{meters / 1000:.2f} km".replace(".", ",")


def pct(value: float) -> str:
    return f"{value:.2f} %".replace(".", ",")
