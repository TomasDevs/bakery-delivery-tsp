import random

import pytest

from tsp import load_instance, nearest_neighbour, route_length, validate_route
from tsp.heuristics import local_search, or_opt, two_opt


@pytest.fixture(scope="module")
def inst():
    return load_instance()


@pytest.fixture(scope="module")
def random_routes(inst):
    rng = random.Random(42)
    routes = []
    for _ in range(20):
        stores = inst.stores[:]
        rng.shuffle(stores)
        routes.append([inst.depot, *stores, inst.depot])
    return routes


def all_reversals(route):
    for i in range(1, len(route) - 2):
        for j in range(i + 1, len(route) - 1):
            yield route[:i] + route[i : j + 1][::-1] + route[j + 1 :]


def all_relocations(route, max_segment=3):
    n = len(route)
    for length in range(1, max_segment + 1):
        for i in range(1, n - length):
            segment, rest = route[i : i + length], route[:i] + route[i + length :]
            for at in range(1, len(rest)):
                yield rest[:at] + segment + rest[at:]


def test_two_opt_reaches_local_optimum(inst, random_routes):
    # delta se počítá přes prefixové součty; tady se ověřuje proti přepočtu celé trasy
    for start in random_routes[:5]:
        route, _ = two_opt(inst, start)
        validate_route(inst, route)
        length = route_length(inst, route)
        assert length <= route_length(inst, start)
        assert all(route_length(inst, r) >= length for r in all_reversals(route))


def test_or_opt_reaches_local_optimum(inst, random_routes):
    for start in random_routes[:5]:
        route, _ = or_opt(inst, start)
        validate_route(inst, route)
        length = route_length(inst, route)
        assert length <= route_length(inst, start)
        assert all(route_length(inst, r) >= length for r in all_relocations(route))


def test_local_search_is_local_optimum_for_both(inst, random_routes):
    for start in random_routes:
        route, _, _ = local_search(inst, start)
        validate_route(inst, route)
        length = route_length(inst, route)
        assert all(route_length(inst, r) >= length for r in all_reversals(route))
        assert all(route_length(inst, r) >= length for r in all_relocations(route))


def test_two_opt_handles_asymmetry(inst):
    # obrácení úseku mění délku i uvnitř úseku: výsledek musí sedět s přepočtem
    route, moves = two_opt(inst, nearest_neighbour(inst))
    assert moves > 0
    assert route_length(inst, route) == 68963


def test_nearest_neighbour_with_local_search(inst):
    route, _, _ = local_search(inst, nearest_neighbour(inst))
    assert route_length(inst, route) == 66005
