"""Did valence fall in the 1990s because genres changed, or within genres?

Genres are rough groups built from Spotify's artist tags. An artist can match
several groups, so the first match in the chosen order wins, and the split is
repeated with different orders to check that the answer doesn't depend on it.
"""
import ast
import re

import pandas as pd

from load_data import load_data
from report import save_report

PATTERNS = {
    "hip-hop": r"hip hop|\brap\b|hip pop|hyphy|crunk|\btrap\b|bounce",
    "r&b": r"r&b|urban contemporary|new jack|quiet storm|soul|motown|funk",
    "country": r"country",
    "rock": r"rock|metal|grunge|new wave|punk|permanent wave|new romantic",
    "pop": r"pop|dance|disco|freestyle|boy band|girl group|house|mellow gold|adult standards",
}
ORDERS = [
    ["hip-hop", "r&b", "country", "rock", "pop"],
    ["country", "rock", "r&b", "hip-hop", "pop"],
    ["pop", "rock", "country", "r&b", "hip-hop"],
]


def parse_tags(value):
    if pd.isna(value):
        return []
    return ast.literal_eval(value) if value.startswith("[") else [value]


def assign_genre(tags, order):
    if not tags:
        return "no tags"
    for genre in order:
        if any(re.search(PATTERNS[genre], tag) for tag in tags):
            return genre
    return "other"


def split_change(before, after):
    """Split the change in mean valence into genre mix and within-genre parts."""
    t = pd.DataFrame({
        "share_80s": before["genre"].value_counts(normalize=True),
        "share_90s": after["genre"].value_counts(normalize=True),
        "valence_80s": before.groupby("genre")["valence"].mean(),
        "valence_90s": after.groupby("genre")["valence"].mean(),
    })
    mix = ((t["share_90s"] - t["share_80s"]) * (t["valence_80s"] + t["valence_90s"]) / 2).sum()
    within = ((t["valence_90s"] - t["valence_80s"]) * (t["share_80s"] + t["share_90s"]) / 2).sum()
    return t, mix, within


def main():
    df = load_data()
    df["decade"] = df["first_week"].dt.year // 10 * 10
    df = df[df["decade"].isin([1980, 1990])]
    df["tags"] = df["spotify_genre"].map(parse_tags)

    for i, order in enumerate(ORDERS):
        df["genre"] = df["tags"].map(lambda tags: assign_genre(tags, order))
        print(f"\nFirst match wins: {' > '.join(order)}")
        for name, d in (("All songs", df), ("Top 10", df[df["peak_position"] <= 10])):
            table, mix, within = split_change(d[d["decade"] == 1980], d[d["decade"] == 1990])
            if i == 0:
                print(table.round(3).to_string())
            print(f"{name}: total {mix + within:+.3f} = genre mix {mix:+.3f}, within genres {within:+.3f}")

    sad, energetic = df["valence"] < 0.4, df["energy"] >= 0.5
    shares = pd.DataFrame({
        "very happy (valence >= 0.8)": df["valence"] >= 0.8,
        "sad, energy >= 0.5": sad & energetic,
        "sad, energy < 0.5": sad & ~energetic,
    }).groupby(df["decade"]).mean()
    print("\nShare of songs (sad = valence < 0.4)")
    print(shares.T.round(3).to_string())


if __name__ == "__main__":
    save_report(main, "genre.txt")
