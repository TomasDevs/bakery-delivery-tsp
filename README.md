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
   a dále kombinací 2-opt + Or-opt.

| Úloha | Funkce v `main.py` | Použité metody | Výstup |
|---|---|---|---|
| 1 | `task1` | `exact.brute_force`, `heuristics.nearest_neighbour` | `output/task1.csv` |
| 2 | `task2` | `heuristics.nearest_neighbour`, `two_opt`, `local_search` | `output/task2.csv`, `output/task2_best.json` |

### Poznámka k 2-opt u asymetrické matice

2-opt odstraní dvě hrany a úsek trasy mezi nimi obrátí. U symetrické matice se délka obráceného
úseku nemění, takže stačí porovnat čtyři hrany. Tady se ale obrácením změní směr všech hran
v úseku, a tím i jejich délka. Změna délky se proto počítá včetně celého obráceného úseku
(přes prefixové součty, aby výpočet tahu zůstal O(1)).

Or-opt přesouvá úsek 1–3 prodejen jinam v trase bez obrácení, takže na asymetrii nezáleží.

## Struktura

```
main.py            spuštění úloh
tsp/instance.py    načtení a kontrola dat
tsp/route.py       délka a kontrola trasy
tsp/heuristics.py  heuristiky (nejbližší soused, 2-opt, Or-opt)
tsp/exact.py       přesné metody (úplný výčet)
tsp/output.py      ukládání výsledků
tests/             testy
output/            vygenerované výsledky
```

Trasa je seznam míst od pekárny zpět do pekárny, např. `[26, 4, 7, 8, 3, 6, 5, 1, 2, 26]`.
