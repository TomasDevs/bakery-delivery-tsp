"""Heuristiky pro asymetrický TSP.

Konstrukční: nearest_neighbour. Zlepšující: two_opt, or_opt, local_search.
Zlepšující heuristiky používají strategii best improvement: v každém kroku
provedou nejlepší zlepšující tah, dokud nějaký existuje (lokální optimum).
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence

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


def two_opt(inst: Instance, route: Sequence[int]) -> tuple[Route, int]:
    """2-opt: odstraní dvě hrany a úsek mezi nimi obrátí. Vrací (trasa, počet tahů).

    U asymetrické matice se obrácením úseku změní směr všech jeho vnitřních hran,
    takže nestačí porovnat čtyři hrany jako u symetrického TSP. Délky úseku po směru
    a proti směru se proto počítají z prefixových součtů, aby byl tah pořád O(1).
    """
    route = list(route)
    d = inst.d
    moves = 0
    while True:
        n = len(route)
        fwd, bwd = [0], [0]
        for a, b in zip(route, route[1:]):
            fwd.append(fwd[-1] + d(a, b))
            bwd.append(bwd[-1] + d(b, a))

        best_delta, best_move = 0, None
        for i in range(1, n - 2):
            for j in range(i + 1, n - 1):
                # obrací se route[i..j]; mění se hrany do i, z j a celý vnitřek úseku
                delta = (
                    d(route[i - 1], route[j]) + d(route[i], route[j + 1])
                    - d(route[i - 1], route[i]) - d(route[j], route[j + 1])
                    + (bwd[j] - bwd[i]) - (fwd[j] - fwd[i])
                )
                if delta < best_delta:
                    best_delta, best_move = delta, (i, j)

        if best_move is None:
            return route, moves
        i, j = best_move
        route[i : j + 1] = reversed(route[i : j + 1])
        moves += 1


def or_opt(inst: Instance, route: Sequence[int], max_segment: int = 3) -> tuple[Route, int]:
    """Or-opt: přesune úsek 1–3 sousedních prodejen jinam v trase. Vrací (trasa, počet tahů).

    Úsek se vkládá ve stejném směru, takže na asymetrii nezáleží a stačí
    porovnat hrany kolem původního a nového místa.
    """
    route = list(route)
    d = inst.d
    moves = 0
    while True:
        n = len(route)
        best_delta, best_move = 0, None
        for length in range(1, max_segment + 1):
            for i in range(1, n - length):
                prev, first, last, nxt = route[i - 1], route[i], route[i + length - 1], route[i + length]
                removal_gain = d(prev, first) + d(last, nxt) - d(prev, nxt)
                for k in range(n - 1):
                    if i - 1 <= k <= i + length - 1:  # hrany kolem úseku = stejné místo
                        continue
                    a, b = route[k], route[k + 1]
                    delta = d(a, first) + d(last, b) - d(a, b) - removal_gain
                    if delta < best_delta:
                        best_delta, best_move = delta, (i, length, k)

        if best_move is None:
            return route, moves
        i, length, k = best_move
        segment = route[i : i + length]
        rest = route[:i] + route[i + length :]
        at = k + 1 if k < i else k + 1 - length
        route = rest[:at] + segment + rest[at:]
        moves += 1


def local_search(inst: Instance, route: Sequence[int]) -> tuple[Route, int, int]:
    """Střídá 2-opt a Or-opt, dokud ani jeden trasu nezlepší. Vrací (trasa, tahy 2-opt, tahy Or-opt)."""
    route = list(route)
    total_2opt = total_oropt = 0
    while True:
        route, m2 = two_opt(inst, route)
        route, mo = or_opt(inst, route)
        total_2opt += m2
        total_oropt += mo
        if mo == 0:
            return route, total_2opt, total_oropt
