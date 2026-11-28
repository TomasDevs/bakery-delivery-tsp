"""Načtení instance: místa (adresa, GPS) a matice vzdáleností."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DEPOT = 26


@dataclass(frozen=True)
class Place:
    id: int
    address: str
    lat: float
    lon: float


@dataclass(frozen=True)
class Instance:
    places: dict[int, Place]
    # dist[i][j] = vzdálenost z i do j v metrech; matice je asymetrická
    dist: dict[int, dict[int, int]]
    depot: int = DEPOT

    @property
    def stores(self) -> list[int]:
        return sorted(p for p in self.places if p != self.depot)

    def d(self, i: int, j: int) -> int:
        return self.dist[i][j]


def load_instance(data_dir: Path = DATA_DIR) -> Instance:
    places = _load_places(data_dir / "places.csv")
    dist = _load_distances(data_dir / "distances.csv")

    if set(places) != set(dist):
        raise ValueError("places.csv a distances.csv obsahují jiná místa")
    if DEPOT not in places:
        raise ValueError(f"chybí pekárna (místo {DEPOT})")

    return Instance(places=places, dist=dist)


def _load_places(path: Path) -> dict[int, Place]:
    with path.open(encoding="utf-8", newline="") as f:
        return {
            int(r["id"]): Place(int(r["id"]), r["address"], float(r["lat"]), float(r["lon"]))
            for r in csv.DictReader(f)
        }


def _load_distances(path: Path) -> dict[int, dict[int, int]]:
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        cols = [int(c) for c in next(reader)[1:]]
        dist = {int(row[0]): dict(zip(cols, map(int, row[1:]))) for row in reader}

    for i, row in dist.items():
        if set(row) != set(dist):
            raise ValueError(f"matice není čtvercová (řádek {i})")
        if row[i] != 0:
            raise ValueError(f"nenulová diagonála u místa {i}")
        if any(v <= 0 for j, v in row.items() if j != i):
            raise ValueError(f"nekladná vzdálenost v řádku {i}")
    return dist
