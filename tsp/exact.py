"""Přesné metody: úplný výčet a celočíselné lineární programování (ILP)."""

from __future__ import annotations

import os
import sys
from collections.abc import Iterable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from itertools import permutations

import pulp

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


@dataclass(frozen=True)
class IlpResult:
    route: Route
    length_m: int
    seconds: float


def solve_ilp(
    inst: Instance,
    stores: Iterable[int] | None = None,
    latest_stop: Mapping[int, int] | None = None,
    time_limit: int = 600,
) -> IlpResult:
    """Optimální trasa: ATSP s eliminací podcyklů podle Millera, Tuckera a Zemlina (MTZ).

    x[i, j] = 1, když vozidlo jede z i přímo do j. u[i] je pořadí zastávky prodejny i
    (1 = první prodejna za pekárnou, n = poslední). Podmínky MTZ vynutí u[j] >= u[i] + 1
    pro každou použitou hranu mezi prodejnami, takže u[i] je přesně pořadí zastávky
    a priorita je jen horní mez: latest_stop={10: 8} = prodejna 10 mezi prvními osmi.

    Základní MTZ má slabou LP relaxaci a řešič pak prohledává dlouho. Proto jsou
    podmínky zesílené podle Desrochers a Laporte (1991): liftovaná verze MTZ
    a meze u[i] podle toho, zda je prodejna první nebo poslední zastávkou.
    """
    stores = sorted(inst.stores if stores is None else stores)
    latest_stop = dict(latest_stop or {})
    if not set(latest_stop) <= set(stores):
        raise ValueError("prioritní prodejna není mezi prodejnami úlohy")

    depot, n = inst.depot, len(stores)
    nodes = [depot, *stores]
    arcs = [(i, j) for i in nodes for j in nodes if i != j]

    prob = pulp.LpProblem("atsp_mtz", pulp.LpMinimize)
    x = prob.add_variable_dicts("x", arcs, cat=pulp.LpBinary)
    u = prob.add_variable_dicts("u", stores, lowBound=1, upBound=n)

    prob += pulp.lpSum(inst.d(i, j) * x[i, j] for i, j in arcs)
    for k in nodes:
        prob += pulp.lpSum(x[k, j] for j in nodes if j != k) == 1, f"out_{k}"
        prob += pulp.lpSum(x[i, k] for i in nodes if i != k) == 1, f"in_{k}"
    for i in stores:
        for j in stores:
            if i != j:
                prob += u[i] - u[j] + n * x[i, j] + (n - 2) * x[j, i] <= n - 1, f"mtz_{i}_{j}"
    for i in stores:
        prob += u[i] <= n - (n - 1) * x[depot, i], f"first_{i}"
        prob += u[i] >= 1 + (n - 1) * x[i, depot], f"last_{i}"
        prob += u[i] >= 1 + pulp.lpSum(x[j, i] for j in stores if j != i), f"not_first_{i}"
    for store, last in latest_stop.items():
        prob += u[store] <= last, f"priority_{store}"

    with _silence_stdout():
        stats = prob.solve(pulp.HiGHS(msg=False, gapRel=0, timeLimit=time_limit))
    if stats.status != pulp.LpSolveStatus.Optimal:
        raise RuntimeError(f"řešič nenašel optimum: {stats.status_str}")

    succ = {i: j for i, j in arcs if x[i, j].value() > 0.5}
    route = [depot]
    while len(route) <= n:
        route.append(succ[route[-1]])
    route.append(depot)

    return IlpResult(route, route_length(inst, route), stats.time)


@contextmanager
def _silence_stdout() -> Iterator[None]:
    """HiGHS vypisuje úvodní hlášku z C knihovny i s msg=False, proto se tlumí na úrovni fd."""
    sys.stdout.flush()
    saved = os.dup(1)
    devnull = os.open(os.devnull, os.O_WRONLY)
    try:
        os.dup2(devnull, 1)
        yield
    finally:
        os.dup2(saved, 1)
        os.close(devnull)
        os.close(saved)
