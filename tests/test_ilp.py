from itertools import permutations

import pytest

from tsp import load_instance, nearest_neighbour, route_length, validate_route
from tsp.exact import brute_force, solve_ilp
from tsp.heuristics import local_search


@pytest.fixture(scope="module")
def inst():
    return load_instance()


def test_ilp_matches_brute_force_on_small_instance(inst):
    result = solve_ilp(inst, range(1, 9))
    validate_route(inst, result.route, stores=range(1, 9))
    assert result.length_m == route_length(inst, brute_force(inst, range(1, 9))) == 46643


def test_ilp_priority_matches_brute_force(inst):
    # stejná podmínka jako v úloze 3, jen na malé úloze, kde jde ověřit úplným výčtem
    stores, latest = list(range(1, 9)), {3: 2, 6: 3}
    feasible = [
        p for p in permutations(stores)
        if all(p.index(s) + 1 <= last for s, last in latest.items())
    ]
    expected = min(route_length(inst, [26, *p, 26]) for p in feasible)

    result = solve_ilp(inst, stores, latest_stop=latest)
    assert result.length_m == expected
    assert all(result.route.index(s) <= last for s, last in latest.items())


def test_ilp_full_instance_is_not_worse_than_heuristic(inst):
    result = solve_ilp(inst)
    validate_route(inst, result.route)
    heuristic, _, _ = local_search(inst, nearest_neighbour(inst))
    assert result.length_m <= route_length(inst, heuristic)
    assert result.length_m == 65756


def test_ilp_rejects_unknown_priority_store(inst):
    with pytest.raises(ValueError):
        solve_ilp(inst, range(1, 9), latest_stop={20: 3})
