# Rozvoz pečiva – optimalizace okružní trasy (TSP)

Pekárna každé ráno zásobuje 25 prodejen jedním vozidlem. Vozidlo vyjíždí z pekárny,
navštíví každou prodejnu právě jednou a vrací se zpět. Cílem je co nejkratší trasa.
Jde o problém obchodního cestujícího (TSP), konkrétně jeho **asymetrickou** variantu:
vzdálenost z A do B se může lišit od vzdálenosti z B do A.

## Data

| Soubor | Obsah |
|---|---|
| `data/places.csv` | 26 míst: číslo, adresa, GPS. Prodejny 1–25, místo 26 je pekárna. |
| `data/distances.csv` | matice vzdáleností 26 × 26 v metrech; řádek = odkud, sloupec = kam |

Délky tras se počítají výhradně z matice. Souřadnice GPS slouží jen pro mapy.

## Instalace

Python 3.11 nebo novější.

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Spuštění

```bash
python main.py            # všechny úlohy
python main.py --task 1   # jen vybraná úloha
python -m pytest          # testy
```

Výsledky se vypíšou do konzole a uloží do složky `output/`.

## Úlohy

1. **Malá úloha** – pekárna a prodejny 1–8. Optimum úplným výčtem všech 8! = 40 320 pořadí,
   srovnání s heuristikou nejbližšího souseda.
2. **Celý rozvoz** – všech 25 prodejen. Trasa nejbližším sousedem, zlepšená heuristikou 2-opt
   a dále kombinací 2-opt + Or-opt. Pro posouzení heuristik se počítá i optimum (ILP).
3. **Prioritní prodejny** – prodejny 10, 21 a 24 musí být mezi prvními osmi zastávkami
   (pekárna se nepočítá). Optimum s touto podmínkou a srovnání s optimem bez ní.
4. **Vizualizace** – mapy optimální trasy bez priorit a s prioritami a graf délek tras podle metody.

| Úloha | Funkce v `main.py` | Použité metody | Výstup |
|---|---|---|---|
| 1 | `task1` | `exact.brute_force`, `heuristics.nearest_neighbour` | `output/task1.csv` |
| 2 | `task2` | `heuristics.nearest_neighbour`, `two_opt`, `local_search`, `exact.solve_ilp` | `output/task2.csv`, `output/task2_best.json` |
| 3 | `task3` | `exact.solve_ilp` s parametrem `latest_stop` | `output/task3.csv`, `output/task3_priority.json` |
| 4 | `task4` | `plot.plot_route`, `plot.plot_lengths` (čte výstupy úloh 2 a 3) | `output/map_without_priority.png`, `output/map_with_priority.png`, `output/route_lengths.png` |

Úloha 3 trvá kvůli podmínce priorit necelou minutu, ostatní pár sekund.

### Poznámka k 2-opt u asymetrické matice

2-opt odstraní dvě hrany a úsek trasy mezi nimi obrátí. U symetrické matice se délka obráceného
úseku nemění, takže stačí porovnat čtyři hrany. Tady se ale obrácením změní směr všech hran
v úseku, a tím i jejich délka. Změna délky se proto počítá včetně celého obráceného úseku
(přes prefixové součty, aby výpočet tahu zůstal O(1)).

Or-opt přesouvá úsek 1–3 prodejen jinam v trase bez obrácení, takže na asymetrii nezáleží.

### Model ILP

Optimum se hledá jako celočíselný lineární program (knihovna PuLP, řešič HiGHS):

- binární proměnná `x[i, j] = 1`, když vozidlo jede z místa `i` přímo do `j`; minimalizuje se součet délek použitých hran,
- z každého místa vede právě jedna hrana a do každého místa vede právě jedna hrana,
- podcykly vylučuje formulace **MTZ** (Miller, Tucker, Zemlin): proměnná `u[i]` je pořadí zastávky
  prodejny `i` a pro každou použitou hranu mezi prodejnami platí `u[j] ≥ u[i] + 1`,
- podmínky jsou zesílené podle Desrochers a Laporte (1991), jinak by řešič optimum hledal mnohem déle.

Protože `u[i]` je přímo pořadí zastávky, priorita z úlohy 3 je jen podmínka `u[10], u[21], u[24] ≤ 8`.

### Mapy

Mapy kreslí místa podle GPS a spojnice jako přímé čáry; skutečná délka trasy se vždy bere z matice.
Šipky ukazují směr jízdy, což je u asymetrické matice podstatné. Hustý střed města je zvětšený
ve výřezu, prioritní prodejny jsou oranžově s pořadím zastávky.

![Optimální trasa s prioritami](output/map_with_priority.png)

## Struktura

```
main.py            spuštění úloh
tsp/instance.py    načtení a kontrola dat
tsp/route.py       délka a kontrola trasy
tsp/heuristics.py  heuristiky (nejbližší soused, 2-opt, Or-opt)
tsp/exact.py       přesné metody (úplný výčet, ILP)
tsp/output.py      ukládání a načítání výsledků
tsp/plot.py        mapy a grafy
tests/             testy
output/            vygenerované výsledky
```

Trasa je seznam míst od pekárny zpět do pekárny, např. `[26, 4, 7, 8, 3, 6, 5, 1, 2, 26]`.
