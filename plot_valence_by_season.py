"""Save a bar chart of average valence by season."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from load_data import load_data

OUT = Path(__file__).parent / "valence_by_season.png"
ORDER = ["Winter", "Spring", "Summer", "Fall"]
BLUE, INK, MUTED, GRID, SURFACE = "#2a78d6", "#0b0b0b", "#52514e", "#e1e0d9", "#fcfcfb"

df = load_data()
stats = df.groupby("season")["valence"].agg(["mean", "count"]).loc[ORDER]

fig, ax = plt.subplots(figsize=(8, 5), facecolor=SURFACE)
ax.set_facecolor(SURFACE)
bars = ax.bar(ORDER, stats["mean"], width=0.5, color=BLUE, zorder=2)
ax.bar_label(bars, fmt="%.3f", padding=4, color=INK, fontsize=12)

# Valence runs from 0 to 1, so show the full scale
ax.set_ylim(0, 1)
ax.set_ylabel("Average valence (0 = sad, 1 = happy)", color=MUTED)
ax.set_xticks(range(4), [f"{s}\n{n:,} songs" for s, n in stats["count"].items()])
ax.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)
ax.tick_params(length=0, colors=MUTED, labelsize=11)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color(GRID)

fig.suptitle("Average valence barely changes by season", x=0.03, ha="left",
             color=INK, fontsize=15, fontweight="bold")
fig.text(0.03, 0.895, "Billboard Hot 100 songs, by season of first chart appearance, "
         "Aug 1958 to May 2021", color=MUTED, fontsize=10.5)
fig.tight_layout(rect=(0.015, 0, 1, 0.9))
fig.savefig(OUT, dpi=200, facecolor=SURFACE)
print(stats.round(4))
