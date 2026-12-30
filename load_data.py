"""Load the Billboard Hot 100 dataset, clean it, and add a season column."""
import zipfile
from pathlib import Path

import pandas as pd

CSV_NAME = "billboard_hot_100_spotify_audio_features_enriched.csv"
ZIP_PATH = Path(__file__).parent / f"{CSV_NAME}.zip"

# The genuine chart data ends in May 2021
LAST_DATE = pd.Timestamp("2021-05-31")

# Northern Hemisphere meteorological seasons
SEASONS = {
    12: "Winter", 1: "Winter", 2: "Winter",
    3: "Spring", 4: "Spring", 5: "Spring",
    6: "Summer", 7: "Summer", 8: "Summer",
    9: "Fall", 10: "Fall", 11: "Fall",
}


def load_raw():
    """Return the source file as is, before any cleaning."""
    # The zip also holds a macOS metadata file, so open the CSV by name.
    with zipfile.ZipFile(ZIP_PATH) as z, z.open(CSV_NAME) as f:
        return pd.read_csv(f)


def load_data():
    df = load_raw()
    # Songs without valence have no Spotify audio features to analyze
    df = df.dropna(subset=["valence"])
    # A valence of exactly 0 is a failed reading (tempo and danceability are 0 too)
    df = df[df["valence"] != 0]
    # Keep the first copy of each song: where copies conflict, the later one has
    # an invalid Spotify track ID and implausible chart dates
    df = df.drop_duplicates(subset="song_id", keep="first").reset_index(drop=True)
    for col in ("first_week", "last_week"):
        df[col] = pd.to_datetime(df[col], format="%Y-%m-%d")
    # Fabricated rows: their track IDs use only 0-9 and a-f (real Spotify IDs use
    # 0-9, a-z and A-Z), and they are exactly the rows dated after May 2021
    fake_id = df["spotify_track_id"].str.fullmatch(r"[0-9a-f]{22}", na=False)
    after_cutoff = df["first_week"] > LAST_DATE
    df = df[~(fake_id | after_cutoff)]
    # Without a chart date a song can't be placed in a season or in the date range
    df = df.dropna(subset=["first_week"]).reset_index(drop=True)
    # Season in which the song first appeared on the chart
    df["season"] = df["first_week"].dt.month.map(SEASONS)
    return df


if __name__ == "__main__":
    df = load_data()
    print(df[["song", "performer", "first_week", "season"]].head())
    print(df["season"].value_counts(dropna=False))
