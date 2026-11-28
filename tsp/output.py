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


def save_route(name: str, route: Sequence[int], length_m: int, **extra: object) -> Path:
    """Uloží trasu jako JSON, aby ji mohly použít další úlohy (mapy)."""
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / name
    path.write_text(json.dumps({"route": list(route), "length_m": length_m, **extra}) + "\n", encoding="utf-8")
    return path


def load_route(name: str) -> dict:
    path = OUTPUT_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"chybí {path.name}, nejdřív spusťte úlohy 2 a 3")
    return json.loads(path.read_text(encoding="utf-8"))


def load_csv(name: str) -> list[dict[str, str]]:
    path = OUTPUT_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"chybí {path.name}, nejdřív spusťte úlohy 2 a 3")
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def km(meters: int) -> str:
    """Metry na kilometry s desetinnou čárkou, např. 46643 -> '46,64 km'.

    Zaokrouhluje se v celých číslech, aby 66005 m dalo 66,01 a ne 66,00 (float).
    """
    hundredths = (meters + 5) // 10
    return f"{hundredths // 100},{hundredths % 100:02d} km"


def pct(value: float) -> str:
    return f"{value:.2f} %".replace(".", ",")
