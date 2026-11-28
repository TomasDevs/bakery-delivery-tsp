"""Trasa = seznam míst od pekárny zpět do pekárny, např. [26, 4, 7, ..., 2, 26]."""

from __future__ import annotations

from collections.abc import Iterable, Sequence

from .instance import Instance

Route = list[int]


def route_length(inst: Instance, route: Sequence[int]) -> int:
    """Délka trasy v metrech. Hrany se berou ve směru jízdy (matice je asymetrická)."""
    return sum(inst.d(a, b) for a, b in zip(route, route[1:]))


def validate_route(inst: Instance, route: Sequence[int], stores: Iterable[int] | None = None) -> None:
    """Ověří, že trasa začíná i končí v pekárně a každou prodejnu navštíví právě jednou."""
    expected = sorted(inst.stores if stores is None else stores)
    if len(route) < 2 or route[0] != inst.depot or route[-1] != inst.depot:
        raise ValueError("trasa musí začínat i končit v pekárně")
    if sorted(route[1:-1]) != expected:
        raise ValueError("trasa nenavštíví každou prodejnu právě jednou")


def format_route(route: Sequence[int]) -> str:
    return "-".join(map(str, route))
