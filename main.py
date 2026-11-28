"""Spuštění výpočtů. Bez parametrů spustí všechny úlohy, jinak např. `python main.py --task 1`."""

from __future__ import annotations

import argparse
import time

from tsp import Instance, format_route, load_instance, nearest_neighbour, route_length, validate_route
from tsp.exact import brute_force, solve_ilp
from tsp.heuristics import local_search, two_opt
from tsp.output import OUTPUT_DIR, km, load_csv, load_route, pct, save_csv, save_route
from tsp.plot import plot_lengths, plot_route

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
    """Celý rozvoz: nejbližší soused, zlepšení 2-opt a 2-opt + Or-opt, srovnání s optimem (ILP)."""
    nn = nearest_neighbour(inst)
    after_2opt, moves_2opt = two_opt(inst, nn)
    heuristic, ls_2opt, ls_oropt = local_search(inst, nn)
    optimum = solve_ilp(inst)

    results = [
        ("nearest_neighbour", "Nejbližší soused (NN)", nn, "–"),
        ("nn_2opt", "NN + 2-opt", after_2opt, f"{moves_2opt} tahů"),
        ("nn_2opt_oropt", "NN + 2-opt + Or-opt", heuristic, f"{ls_2opt} + {ls_oropt} tahů"),
        ("optimum_ilp", "Optimum (ILP)", optimum.route, f"{optimum.seconds:.1f} s".replace(".", ",")),
    ]
    nn_len = route_length(inst, nn)

    print("Úloha 2 – celý rozvoz (25 prodejen)")
    print(f"  {'':<22} {'délka':>10}   {'úspora vůči NN':>14}   {'nad optimem':>11}")
    rows = []
    for key, label, route, note in results:
        validate_route(inst, route)
        length = route_length(inst, route)
        saving = (nn_len - length) / nn_len * 100
        gap = (length - optimum.length_m) / optimum.length_m * 100
        print(f"  {label:<22} {km(length):>10}   {pct(saving):>14}   {pct(gap):>11}   ({note})")
        rows.append([key, format_route(route), length, nn_len - length, round(saving, 2), round(gap, 2)])
    print(f"  Optimální trasa: {format_route(optimum.route)}")

    path = save_csv(
        "task2.csv",
        ["method", "route", "length_m", "saving_vs_nn_m", "saving_vs_nn_pct", "gap_to_optimum_pct"],
        rows,
    )
    save_route("task2_best.json", optimum.route, optimum.length_m, method="optimum_ilp")
    print(f"  -> {path.relative_to(path.parent.parent)}, output/task2_best.json")


PRIORITY_STORES = (10, 21, 24)
PRIORITY_LATEST_STOP = 8


def task3(inst: Instance) -> None:
    """Priority: prodejny 10, 21 a 24 mezi prvními osmi zastávkami (pekárna se nepočítá)."""
    print(f"Úloha 3 – prodejny {', '.join(map(str, PRIORITY_STORES))} mezi prvními {PRIORITY_LATEST_STOP} zastávkami")
    print("  (optimum s prioritami se počítá zhruba půl minuty…)", flush=True)
    baseline = solve_ilp(inst)
    constrained = solve_ilp(inst, latest_stop={s: PRIORITY_LATEST_STOP for s in PRIORITY_STORES})

    rows = []
    for key, label, result in (("without_priority", "Bez priorit (optimum)", baseline),
                               ("with_priority", "S prioritami (optimum)", constrained)):
        validate_route(inst, result.route)
        positions = [result.route.index(s) for s in PRIORITY_STORES]  # index v trase = pořadí zastávky
        diff = result.length_m - baseline.length_m
        diff_pct = diff / baseline.length_m * 100
        seconds = f"{result.seconds:.1f} s".replace(".", ",")
        print(f"  {label:<24} {km(result.length_m):>10}   {'+' + km(diff):>10}   {'+' + pct(diff_pct):>8}"
              f"   zastávky {'/'.join(map(str, positions))}   ({seconds})")
        rows.append([key, format_route(result.route), result.length_m, diff, round(diff_pct, 2), *positions])

    if any(constrained.route.index(s) > PRIORITY_LATEST_STOP for s in PRIORITY_STORES):
        raise RuntimeError("trasa s prioritami porušuje podmínku")
    print(f"  Trasa s prioritami: {format_route(constrained.route)}")

    path = save_csv(
        "task3.csv",
        ["variant", "route", "length_m", "diff_m", "diff_pct", *(f"stop_of_{s}" for s in PRIORITY_STORES)],
        rows,
    )
    save_route("task3_priority.json", constrained.route, constrained.length_m,
               priority_stores=list(PRIORITY_STORES), latest_stop=PRIORITY_LATEST_STOP)
    print(f"  -> {path.relative_to(path.parent.parent)}, output/task3_priority.json")


METHOD_LABELS = {
    "nearest_neighbour": "Nejbližší soused",
    "nn_2opt": "NN + 2-opt",
    "nn_2opt_oropt": "NN + 2-opt + Or-opt",
    "optimum_ilp": "Optimum (ILP)",
}


def task4(inst: Instance) -> None:
    """Vizualizace: mapy nejlepší trasy bez priorit a s prioritami, graf délek. Čte výstupy úloh 2 a 3."""
    best, priority = load_route("task2_best.json"), load_route("task3_priority.json")
    for saved in (best, priority):  # uložené trasy musí odpovídat aktuální matici
        validate_route(inst, saved["route"])
        if route_length(inst, saved["route"]) != saved["length_m"]:
            raise ValueError("uložená délka trasy neodpovídá matici, spusťte znovu úlohy 2 a 3")

    maps = [
        plot_route(inst, best["route"], OUTPUT_DIR / "map_without_priority.png",
                   f"Optimální trasa bez priorit – {km(best['length_m'])}"),
        plot_route(inst, priority["route"], OUTPUT_DIR / "map_with_priority.png",
                   f"Optimální trasa s prioritami – {km(priority['length_m'])}",
                   highlight=priority["priority_stores"]),
    ]

    rows = load_csv("task2.csv")
    unknown = [r["method"] for r in rows if r["method"] not in METHOD_LABELS]
    if unknown:
        raise ValueError(f"neznámá metoda {unknown} v task2.csv, spusťte znovu úlohu 2")
    labels = [METHOD_LABELS[r["method"]] for r in rows] + ["Optimum s prioritami"]
    lengths = [int(r["length_m"]) for r in rows] + [priority["length_m"]]
    chart = plot_lengths(labels, lengths, OUTPUT_DIR / "route_lengths.png", "Délka trasy podle metody",
                         highlight=["Optimum s prioritami"])

    print("Úloha 4 – vizualizace")
    for path in (*maps, chart):
        print(f"  -> {path.relative_to(path.parent.parent)}")


TASKS = {1: task1, 2: task2, 3: task3, 4: task4}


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
