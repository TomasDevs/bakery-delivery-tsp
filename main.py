"""Spuštění výpočtů. Bez parametrů spustí všechny úlohy, jinak např. `python main.py --task 1`."""

from __future__ import annotations

import argparse
import time

from tsp import Instance, format_route, load_instance, nearest_neighbour, route_length, validate_route
from tsp.exact import brute_force
from tsp.output import km, pct, save_csv

SMALL_STORES = range(1, 9)


def task1(inst: Instance) -> None:
    """Malá úloha: pekárna + prodejny 1–8, optimum úplným výčtem vs. nejbližší soused."""
    start = time.perf_counter()
    optimum = brute_force(inst, SMALL_STORES)
    elapsed = time.perf_counter() - start
    nn = nearest_neighbour(inst, SMALL_STORES)

    for route in (optimum, nn):
        validate_route(inst, route, SMALL_STORES)

    opt_len, nn_len = route_length(inst, optimum), route_length(inst, nn)
    deviation = (nn_len - opt_len) / opt_len * 100

    print("Úloha 1 – malá úloha (prodejny 1–8)")
    print(f"  Optimum (úplný výčet): {km(opt_len):>10}   {format_route(optimum)}   [{elapsed:.2f} s]".replace(".", ","))
    print(f"  Nejbližší soused:      {km(nn_len):>10}   {format_route(nn)}")
    print(f"  Odchylka NN od optima: {pct(deviation):>10}")

    path = save_csv(
        "task1.csv",
        ["method", "route", "length_m", "deviation_pct"],
        [
            ["optimum_brute_force", format_route(optimum), opt_len, 0.0],
            ["nearest_neighbour", format_route(nn), nn_len, round(deviation, 2)],
        ],
    )
    print(f"  -> {path.relative_to(path.parent.parent)}")


TASKS = {1: task1}


def main() -> None:
    parser = argparse.ArgumentParser(description="Optimalizace okružní trasy rozvozu pečiva (TSP).")
    parser.add_argument("--task", type=int, choices=sorted(TASKS), help="spustit jen jednu úlohu")
    args = parser.parse_args()

    inst = load_instance()
    for number in [args.task] if args.task else sorted(TASKS):
        TASKS[number](inst)
        print()


if __name__ == "__main__":
    main()
