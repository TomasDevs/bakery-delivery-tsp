import pytest

from tsp import load_instance, nearest_neighbour, route_length, validate_route


@pytest.fixture(scope="module")
def inst():
    return load_instance()


def test_instance_shape(inst):
    assert inst.depot == 26
    assert inst.stores == list(range(1, 26))
    assert inst.places[26].address == "Pekárna"


def test_matrix_is_asymmetric(inst):
    assert inst.d(1, 2) == 5387
    assert inst.d(2, 1) == 5538


def test_route_length_follows_direction(inst):
    there_and_back = route_length(inst, [26, 1, 2, 26])
    reversed_route = route_length(inst, [26, 2, 1, 26])
    assert there_and_back == inst.d(26, 1) + inst.d(1, 2) + inst.d(2, 26)
    assert there_and_back != reversed_route


def test_validate_route_rejects_missing_store(inst):
    with pytest.raises(ValueError):
        validate_route(inst, [26, 1, 2, 26], stores=[1, 2, 3])


def test_nearest_neighbour_small(inst):
    route = nearest_neighbour(inst, stores=range(1, 9))
    validate_route(inst, route, stores=range(1, 9))
    assert route == [26, 2, 1, 4, 7, 8, 5, 6, 3, 26]
    assert route_length(inst, route) == 49156


def test_nearest_neighbour_full(inst):
    route = nearest_neighbour(inst)
    validate_route(inst, route)
    assert route_length(inst, route) == 91183
