"""Spuštění výpočtů. Bez parametrů spustí všechny úlohy, jinak např. `python main.py --task 1`."""

from __future__ import annotations

import argparse
import time

from tsp import Instance, format_route, load_instance, nearest_neighbour, route_length, validate_route
from tsp.exact import brute_force
from tsp.heuristics import local_search, two_opt
from tsp.output import km, pct, save_csv, save_route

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


def task2(inst: Instance) -> None:
    """Celý rozvoz: nejbližší soused, zlepšení 2-opt a následně 2-opt + Or-opt."""
    nn = nearest_neighbour(inst)
    after_2opt, moves_2opt = two_opt(inst, nn)
    best, ls_2opt, ls_oropt = local_search(inst, nn)

    results = [
        ("nearest_neighbour", "Nejbližší soused (NN)", nn, "–"),
        ("nn_2opt", "NN + 2-opt", after_2opt, f"{moves_2opt} tahů"),
        ("nn_2opt_oropt", "NN + 2-opt + Or-opt", best, f"{ls_2opt} + {ls_oropt} tahů"),
    ]
    nn_len = route_length(inst, nn)

    print("Úloha 2 – celý rozvoz (25 prodejen)")
    rows = []
    for key, label, route, moves in results:
        validate_route(inst, route)
        length = route_length(inst, route)
        saving = (nn_len - length) / nn_len * 100
        print(f"  {label:<22} {km(length):>10}   úspora {pct(saving):>8}   ({moves})")
        rows.append([key, format_route(route), length, nn_len - length, round(saving, 2)])
    print(f"  Nejlepší trasa: {format_route(best)}")

    path = save_csv("task2.csv", ["method", "route", "length_m", "saving_vs_nn_m", "saving_vs_nn_pct"], rows)
    save_route("task2_best.json", best, route_length(inst, best), method="nn_2opt_oropt")
    print(f"  -> {path.relative_to(path.parent.parent)}, output/task2_best.json")


TASKS = {1: task1, 2: task2}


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
