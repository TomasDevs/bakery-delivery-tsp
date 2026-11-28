from itertools import permutations

import pytest

from tsp import load_instance, nearest_neighbour, route_length, validate_route
from tsp.exact import brute_force


@pytest.fixture(scope="module")
def inst():
    return load_instance()


def test_brute_force_small(inst):
    route = brute_force(inst, range(1, 9))
    validate_route(inst, route, stores=range(1, 9))
    assert route == [26, 4, 7, 8, 3, 6, 5, 1, 2, 26]
    assert route_length(inst, route) == 46643


def test_brute_force_matches_manual_enumeration(inst):
    stores = [3, 10, 17]
    manual = min(route_length(inst, [26, *p, 26]) for p in permutations(stores))
    assert route_length(inst, brute_force(inst, stores)) == manual


def test_brute_force_not_worse_than_heuristic(inst):
    stores = range(1, 9)
    assert route_length(inst, brute_force(inst, stores)) <= route_length(inst, nearest_neighbour(inst, stores))


def test_brute_force_refuses_large_instance(inst):
    with pytest.raises(ValueError):
        brute_force(inst, range(1, 12))
