"""Save a bar chart of average valence by decade first charted, top 10 hits only."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from load_data import load_data

OUT = Path(__file__).parent / "valence_by_decade_top10.png"
BLUE, INK, MUTED, GRID, SURFACE = "#2a78d6", "#0b0b0b", "#52514e", "#e1e0d9", "#fcfcfb"

df = load_data()
df = df[df["peak_position"] <= 10]
decade = df["first_week"].dt.year // 10 * 10
stats = df.groupby(decade)["valence"].agg(["mean", "count"])
# The data starts in Aug 1958 and ends in May 2021, so these two are partial
labels = [{1950: "1958–59", 2020: "2020–21"}.get(d, f"{d}s") for d in stats.index]

fig, ax = plt.subplots(figsize=(10, 5.5), facecolor=SURFACE)
ax.set_facecolor(SURFACE)
bars = ax.bar(labels, stats["mean"], width=0.6, color=BLUE, zorder=2)
ax.bar_label(bars, fmt="%.2f", padding=4, color=INK, fontsize=12,
             bbox={"facecolor": SURFACE, "edgecolor": "none", "pad": 1})

# Valence runs from 0 to 1, so show the full scale
ax.set_ylim(0, 1)
ax.set_ylabel("Average valence (0 = sad, 1 = happy)", color=MUTED)
ax.set_xticks(range(len(labels)), [f"{s}\n{n:,} hits" for s, n in zip(labels, stats["count"])])
ax.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)
ax.tick_params(length=0, colors=MUTED, labelsize=11)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color(GRID)

fig.suptitle("Top 10 hits also turned sadder in the 1990s", x=0.03, ha="left",
             color=INK, fontsize=15, fontweight="bold")
fig.text(0.03, 0.895, "Songs that peaked in the Billboard top 10, by decade of first chart appearance, "
         "Aug 1958 to May 2021", color=MUTED, fontsize=10.5)
fig.tight_layout(rect=(0.015, 0, 1, 0.9))
fig.savefig(OUT, dpi=200, facecolor=SURFACE)
print(stats.round(4))
