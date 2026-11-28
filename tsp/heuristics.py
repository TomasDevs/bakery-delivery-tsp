"""Heuristiky pro asymetrický TSP."""

from __future__ import annotations

from collections.abc import Iterable

from .instance import Instance
from .route import Route


def nearest_neighbour(inst: Instance, stores: Iterable[int] | None = None) -> Route:
    """Nejbližší soused se startem v pekárně.

    Z aktuálního místa jede vždy do nejbližší nenavštívené prodejny. Při shodě
    vzdáleností rozhoduje nižší číslo prodejny, aby byl výsledek deterministický.
    """
    unvisited = set(inst.stores if stores is None else stores)
    route = [inst.depot]
    while unvisited:
        here = route[-1]
        nxt = min(unvisited, key=lambda j: (inst.d(here, j), j))
        route.append(nxt)
        unvisited.remove(nxt)
    route.append(inst.depot)
    return route
