import pytest

from tsp import load_instance, nearest_neighbour
from tsp.plot import plot_lengths, plot_route


@pytest.fixture(scope="module")
def inst():
    return load_instance()


def test_plot_route_writes_png(inst, tmp_path):
    path = plot_route(inst, nearest_neighbour(inst), tmp_path / "map.png", "test", highlight=[10, 21, 24])
    assert path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_plot_lengths_writes_png(tmp_path):
    path = plot_lengths(["A", "B"], [91183, 65756], tmp_path / "lengths.png", "test", highlight=["B"])
    assert path.stat().st_size > 0
