"""Mapy tras a graf délek (matplotlib, PNG).

Spojnice jsou přímé (schematické), skutečná délka trasy se bere z matice.
Zeměpisná délka se násobí cos(šířky), aby měly obě osy přibližně stejné měřítko.
Hustý střed města je ve výřezu, jinak by se popisky prodejen překrývaly.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402
from matplotlib.transforms import Bbox  # noqa: E402

from .instance import Instance  # noqa: E402
from .output import km  # noqa: E402

BLUE = "#4472c4"
ORANGE = "#ed7d31"
GREY = "#595959"
GRID = "#e7e6e6"
DPI = 200

# výřez hustého středu: (min lon, max lon, min lat, max lat) a jeho umístění v mapě (zlomky os)
ZOOM_BOX = (14.373, 14.433, 50.0765, 50.1045)
ZOOM_AXES = (0.015, 0.55, 0.6, 0.44)


@dataclass
class _Label:
    xy: tuple[float, float]
    text: str
    direction: tuple[float, float]  # preferovaný směr (jednotkový vektor)
    distance: float  # odstup od bodu v pt
    style: dict


def plot_route(
    inst: Instance,
    route: Sequence[int],
    path: Path,
    title: str,
    highlight: Iterable[int] = (),
) -> Path:
    """Mapa jedné trasy. Šipky ukazují směr jízdy, u zvýrazněných prodejen je pořadí zastávky."""
    highlight = set(highlight)
    lat0 = math.radians(sum(p.lat for p in inst.places.values()) / len(inst.places))
    scale = math.cos(lat0)
    xy = {i: (p.lon * scale, p.lat) for i, p in inst.places.items()}

    lon_min, lon_max, lat_min, lat_max = ZOOM_BOX
    # okraj kolem výřezu, aby se do něj vešly i popisky krajních prodejen
    pad_x, pad_y = 0.14 * (lon_max - lon_min) * scale, 0.12 * (lat_max - lat_min)
    x0, x1 = lon_min * scale - pad_x, lon_max * scale + pad_x
    y0, y1 = lat_min - pad_y, lat_max + pad_y
    in_zoom = {i for i, (x, y) in xy.items() if x0 <= x <= x1 and y0 <= y <= y1}

    fig, ax = plt.subplots(figsize=(7.5, 7.5))
    main_labels = _draw_route(ax, inst, xy, route, highlight, labelled=set(inst.places) - in_zoom, size=1.0)
    _style_axes(ax, scale)
    ax.margins(0.06)
    ax.set_title(title, fontsize=11)
    ax.set_xlabel("zeměpisná délka [°E]", fontsize=9)
    ax.set_ylabel("zeměpisná šířka [°N]", fontsize=9)
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=GREY, lw=0.8, ls="--", zorder=1))

    # mapu nahoře prodloužíme, aby výřez ležel celý nad daty a nezakrýval je
    ax.autoscale_view()
    y_low, y_high = ax.get_ylim()
    ax.set_ylim(y_low, max(y_high, y_low + (y1 + 0.004 - y_low) / ZOOM_AXES[1]))

    zoom = ax.inset_axes(ZOOM_AXES)
    zoom_labels = _draw_route(zoom, inst, xy, route, highlight, labelled=in_zoom, size=1.25)
    zoom.set_xlim(x0, x1)
    zoom.set_ylim(y0, y1)
    zoom.set_aspect("equal")
    zoom.set_xticks([])
    zoom.set_yticks([])
    zoom.set_facecolor("white")
    for spine in zoom.spines.values():
        spine.set_edgecolor(GREY)
    zoom.set_title("výřez: střed", fontsize=8, color=GREY, pad=3)

    legend = [
        Line2D([], [], marker="s", ls="", color=GREY, markersize=8, label="pekárna"),
        Line2D([], [], marker="o", ls="", mfc="white", mec=BLUE, markersize=6, label="prodejna"),
        Line2D([], [], color=BLUE, lw=1.2, marker=">", markersize=5, label="směr jízdy"),
    ]
    if highlight:
        legend.insert(2, Line2D([], [], marker="o", ls="", color=ORANGE, markersize=8,
                                label="prioritní prodejna (pořadí zastávky)"))
    legend_box = ax.legend(handles=legend, loc="lower right", fontsize=8, frameon=True)

    fig.tight_layout()
    # popisky až po rozvržení, kdy jsou známé skutečné pozice v obrázku
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    points = [xy[i] for i in route]
    _place_labels(fig, ax, main_labels, points,
                  obstacles=[zoom.get_tightbbox(renderer), legend_box.get_window_extent(renderer)])
    _place_labels(fig, zoom, zoom_labels, points)
    return _save(fig, path)


def _draw_route(ax: Axes, inst: Instance, xy, route, highlight: set[int], labelled: set[int],
                size: float) -> list[_Label]:
    """Nakreslí šipky a body; popisky jen připraví, umístí je _place_labels."""
    for a, b in zip(route, route[1:]):
        ax.add_patch(FancyArrowPatch(
            xy[a], xy[b], arrowstyle="-|>", mutation_scale=10 * size, shrinkA=4 * size, shrinkB=4 * size,
            color=BLUE, lw=1.2, zorder=2,
        ))

    labels = []
    for pos, place_id in enumerate(route[:-1]):
        x, y = xy[place_id]
        if place_id == inst.depot:
            ax.scatter(x, y, s=110 * size, marker="s", color=GREY, zorder=3)
        elif place_id in highlight:
            ax.scatter(x, y, s=150 * size, color=ORANGE, zorder=3)
            ax.annotate(str(place_id), (x, y), ha="center", va="center", fontsize=7 * size,
                        color="white", fontweight="bold", zorder=5)
        else:
            ax.scatter(x, y, s=34 * size, color="white", edgecolors=BLUE, linewidths=1.3, zorder=3)

        if place_id not in labelled:
            continue
        prev_id = route[pos - 1] if pos else route[-2]
        direction = _away_from_neighbours(xy[place_id], xy[prev_id], xy[route[pos + 1]])
        if place_id == inst.depot:
            labels.append(_Label((x, y), "Pekárna", direction, 9 * size,
                                 dict(fontsize=9, fontweight="bold", color=GREY)))
        elif place_id in highlight:
            labels.append(_Label((x, y), f"{pos}. zastávka", direction, 14 * size,
                                 dict(fontsize=8, fontweight="bold", color=ORANGE,
                                      arrowprops=dict(arrowstyle="-", color=ORANGE, lw=0.8, shrinkA=0, shrinkB=5))))
        else:
            labels.append(_Label((x, y), str(place_id), direction, 8 * size, dict(fontsize=8)))

    # prioritní popisky jsou delší, umisťují se jako první
    labels.sort(key=lambda lab: lab.style.get("color") != ORANGE)
    return labels


def _place_labels(fig: plt.Figure, ax: Axes, labels: list[_Label], route_xy: list[tuple[float, float]],
                  obstacles: Iterable[Bbox] = ()) -> None:
    """Hladové umístění popisků: zkouší směry od preferovaného, dokud popisek s ničím nekoliduje.

    Překážky jsou body trasy, spojnice (navzorkované po několika px), dřívější popisky
    a cokoli předané v `obstacles`. Popisek musí ležet celý uvnitř os.
    """
    renderer = fig.canvas.get_renderer()  # volající musí mít obrázek vykreslený (fig.canvas.draw)
    frame = ax.get_window_extent(renderer)
    px = ax.transData.transform(route_xy)

    r = 7 * fig.dpi / 72  # okolí bodu, kam popisek nesmí (px)
    occupied = [Bbox.from_extents(x - r, y - r, x + r, y + r) for x, y in px]
    step = 4 * fig.dpi / 72
    for (xa, ya), (xb, yb) in zip(px, px[1:]):
        n = max(1, int(math.hypot(xb - xa, yb - ya) / step))
        for k in range(n + 1):
            x, y = xa + (xb - xa) * k / n, ya + (yb - ya) * k / n
            occupied.append(Bbox.from_extents(x - 1, y - 1, x + 1, y + 1))
    occupied.extend(obstacles)

    def fits(box: Bbox) -> bool:
        inside = frame.contains(box.x0, box.y0) and frame.contains(box.x1, box.y1)
        return inside and not any(box.overlaps(o) for o in occupied)

    def make(lab: _Label, angle: float):
        dx, dy = math.cos(angle), math.sin(angle)
        text = ax.annotate(
            lab.text, lab.xy, xytext=(dx * lab.distance, dy * lab.distance), textcoords="offset points",
            ha="left" if dx > 0.3 else "right" if dx < -0.3 else "center",
            va="bottom" if dy > 0.3 else "top" if dy < -0.3 else "center",
            zorder=4, bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.3), **lab.style,
        )
        return text, text.get_window_extent(renderer)

    for lab in labels:
        base = math.atan2(lab.direction[1], lab.direction[0])
        chosen = None
        for step in (0, 1, -1, 2, -2, 3, -3, 4):
            text, box = make(lab, base + step * math.pi / 4)
            if fits(box):
                chosen = box
                break
            text.remove()
        if chosen is None:  # nikde volno: zůstane preferovaný směr
            _, chosen = make(lab, base)
        occupied.append(chosen)


def _style_axes(ax: Axes, scale: float) -> None:
    ax.set_aspect("equal")
    # osa x je v násobcích cos(šířky); popisky vracíme do stupňů
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v / scale:.2f}"))
    ax.tick_params(labelsize=8)
    ax.grid(color=GRID, lw=0.5)


def plot_lengths(labels: Sequence[str], lengths_m: Sequence[int], path: Path, title: str,
                 highlight: Iterable[str] = ()) -> Path:
    """Vodorovný sloupcový graf délek tras."""
    highlight = set(highlight)
    fig, ax = plt.subplots(figsize=(7, 0.5 * len(labels) + 1.2))
    values = [m / 1000 for m in lengths_m]
    colors = [ORANGE if label in highlight else BLUE for label in labels]
    bars = ax.barh(labels, values, color=colors, height=0.6)
    ax.invert_yaxis()
    for bar, meters in zip(bars, lengths_m):
        ax.annotate(km(meters), (bar.get_width(), bar.get_y() + bar.get_height() / 2),
                    xytext=(4, 0), textcoords="offset points", va="center", fontsize=8)
    ax.set_xlim(0, max(values) * 1.15)
    ax.set_xlabel("délka trasy [km]", fontsize=9)
    ax.set_title(title, fontsize=11)
    ax.tick_params(labelsize=8)
    ax.grid(axis="x", color=GRID, lw=0.5)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    return _save(fig, path)


def _away_from_neighbours(p, prev, nxt) -> tuple[float, float]:
    """Jednotkový směr od sousedů na trase, aby popisek nepřekrýval spojnice."""
    vx = 2 * p[0] - prev[0] - nxt[0]
    vy = 2 * p[1] - prev[1] - nxt[1]
    norm = math.hypot(vx, vy)
    if norm < 1e-9:
        return (0.7, 0.7)
    return (vx / norm, vy / norm)


def _save(fig: plt.Figure, path: Path) -> Path:
    path.parent.mkdir(exist_ok=True)
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return path
