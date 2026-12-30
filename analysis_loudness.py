"""Could louder production explain the 1990s fall in valence?

Valence is a model's score of the audio, so a change in mastering might shift it.
Compares the timing of the two trends, then checks how they relate song by song.
"""
import statsmodels.formula.api as smf

from load_data import load_data
from report import save_report

MODELS = [
    "valence ~ nineties",
    "valence ~ nineties + loudness",
    "valence ~ nineties + energy",
    "valence ~ nineties + loudness + energy",
]


def main():
    df = load_data()
    df["year"] = df["first_week"].dt.year
    df = df[df["year"].between(1980, 2000)]

    yearly = df.groupby("year")[["valence", "loudness"]].mean()
    print("Yearly averages (loudness in dB, closer to 0 is louder)")
    print(yearly.assign(songs=df.groupby("year").size()).round(3).to_string())

    print("\nChange in the yearly average")
    for start, end in ((1987, 1991), (1991, 2000)):
        change = yearly.loc[end] - yearly.loc[start]
        print(f"{start} to {end}: valence {change['valence']:+.3f}, loudness {change['loudness']:+.1f} dB")

    # Compare songs with others from the same year, so the shared trend drops out
    columns = ["valence", "loudness", "energy"]
    within = df[columns] - df.groupby("year")[columns].transform("mean")
    print(f"\nWithin-year correlation of valence and loudness: {within['valence'].corr(within['loudness']):+.2f}")

    print("\n1990s minus 1980s valence gap, holding other features constant")
    songs = df[df["year"] < 2000].assign(nineties=lambda d: (d["year"] >= 1990).astype(int))
    for formula in MODELS:
        fit = smf.ols(formula, songs).fit()
        loud = f", loudness effect {fit.params['loudness']:+.4f} per dB" if "loudness" in fit.params else ""
        print(f"{formula}: {fit.params['nineties']:+.3f}{loud}")


if __name__ == "__main__":
    save_report(main, "loudness.txt")
