"""Přesné metody."""

from __future__ import annotations

from collections.abc import Iterable
from itertools import permutations

from .instance import Instance
from .route import Route, route_length


def brute_force(inst: Instance, stores: Iterable[int]) -> Route:
    """Úplný výčet všech pořadí prodejen. Použitelné jen pro malé úlohy (n! tras)."""
    stores = sorted(stores)
    if len(stores) > 10:
        raise ValueError(f"úplný výčet pro {len(stores)} prodejen by trval příliš dlouho")

    depot = inst.depot
    best = min(permutations(stores), key=lambda p: route_length(inst, (depot, *p, depot)))
    return [depot, *best, depot]
