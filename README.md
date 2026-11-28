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

## Struktura

```
main.py            spuštění úloh
tsp/instance.py    načtení a kontrola dat
tsp/route.py       délka a kontrola trasy
tsp/heuristics.py  heuristiky (nejbližší soused)
tsp/exact.py       přesné metody (úplný výčet)
tsp/output.py      ukládání výsledků
tests/             testy
output/            vygenerované výsledky
```

Trasa je seznam míst od pekárny zpět do pekárny, např. `[26, 4, 7, 8, 3, 6, 5, 1, 2, 26]`.
