"""Save a line chart of yearly average valence and loudness, 1980 to 2000."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from load_data import load_data

OUT = Path(__file__).parent / "valence_by_year.png"
BLUE, INK, MUTED, GRID, SURFACE = "#2a78d6", "#0b0b0b", "#52514e", "#e1e0d9", "#fcfcfb"

df = load_data()
year = df["first_week"].dt.year
yearly = df.groupby(year)[["valence", "loudness"]].mean().loc[1980:2000]

fig, axes = plt.subplots(2, 1, figsize=(10, 7.5), sharex=True, facecolor=SURFACE,
                         height_ratios=[3, 2])
panels = [
    ("valence", "Average valence (higher = happier)", (0.5, 0.75), "{:.2f}"),
    ("loudness", "Average loudness (dB)", (-12, -4), "{:.1f}"),
]
for ax, (col, title, limits, fmt) in zip(axes, panels):
    ax.set_facecolor(SURFACE)
    ax.axvspan(1987, 1991, color=GRID, alpha=0.5, linewidth=0, zorder=0)
    ax.plot(yearly.index, yearly[col], color=BLUE, linewidth=2, zorder=2)
    for y in (1987, 1991, 2000):
        ax.plot(y, yearly.loc[y, col], "o", color=BLUE, markersize=8,
                markeredgecolor=SURFACE, markeredgewidth=2, zorder=3)
        ax.annotate(fmt.format(yearly.loc[y, col]).replace("-", "−"), (y, yearly.loc[y, col]),
                    xytext=(8 if y == 1991 else 0, 10), textcoords="offset points",
                    ha="left" if y == 1991 else "center", color=INK, fontsize=12)
    ax.set_ylim(*limits)
    ax.set_title(title, loc="left", color=MUTED, fontsize=11)
    ax.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)
    ax.tick_params(length=0, colors=MUTED, labelsize=11)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
axes[1].set_xticks(range(1980, 2001, 2))
axes[1].set_xlim(1979.5, 2000.8)

fig.suptitle("Most of the drop in valence came before songs got louder", x=0.03, ha="left",
             color=INK, fontsize=15, fontweight="bold")
fig.text(0.03, 0.925, "Billboard Hot 100 songs by year of first chart appearance. "
         "Shaded: 1987 to 1991. Axes are zoomed in.", color=MUTED, fontsize=10.5)
fig.tight_layout(rect=(0.015, 0, 1, 0.92))
fig.savefig(OUT, dpi=200, facecolor=SURFACE)
