"""Compare songs dropped for missing valence with the songs that were kept.

Asks whether the dropped songs could explain the fall in valence over time.
"""
import pandas as pd

from load_data import load_data, load_raw
from report import save_report

PEAK_BANDS = [0, 10, 20, 40, 60, 80, 100]


def add_columns(df):
    return df.assign(
        decade=df["first_week"].dt.year // 10 * 10,
        band=pd.cut(df["peak_position"], PEAK_BANDS),
    )


def load_missing():
    """Songs with no valence, one row each. Two undated songs are left out."""
    raw = load_raw()
    missing = raw[raw["valence"].isna() & raw["first_week"].notna()]
    missing = missing.drop_duplicates("song_id")
    return missing.assign(first_week=pd.to_datetime(missing["first_week"]))


def summarize(df):
    return df.groupby("decade").agg(
        songs=("song", "size"),
        peak=("peak_position", "mean"),
        weeks=("weeks_on_chart", "mean"),
    )


def main():
    kept, missing = add_columns(load_data()), add_columns(load_missing())

    print("Average peak (lower is better) and weeks on chart")
    table = summarize(kept).join(summarize(missing), lsuffix="_kept", rsuffix="_missing")
    print(table.round(1).to_string())

    # Reweight kept songs so each decade has the peak mix of kept + missing songs
    keys = ["decade", "band"]
    band_mean = kept.groupby(keys, observed=True)["valence"].mean()
    band_size = pd.concat([kept, missing]).groupby(keys, observed=True).size()
    adjusted = (band_mean * band_size).groupby("decade").sum() / band_size.groupby("decade").sum()
    actual = kept.groupby("decade")["valence"].mean()
    print("\nAverage valence, before and after adjusting for peak position")
    print(pd.DataFrame({"actual": actual, "adjusted": adjusted}).round(3).to_string())

    # How happy would missing 1990s songs have to be to erase the drop, if
    # missing 1980s songs matched the kept ones?
    n_kept = (kept["decade"] == 1990).sum()
    n_missing = (missing["decade"] == 1990).sum()
    needed = (actual[1980] * (n_kept + n_missing) - actual[1990] * n_kept) / n_missing
    print(f"\nMissing 1990s songs would need an average valence of {needed:.2f} (max is 1)")


if __name__ == "__main__":
    save_report(main, "missing_songs.txt")
