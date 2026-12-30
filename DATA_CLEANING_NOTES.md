# Data cleaning notes

Source: `billboard_hot_100_spotify_audio_features_enriched.csv.zip` (32,503 rows, 33 columns).
All cleaning happens in `load_data()` in `load_data.py`. The source file is not modified.

## Summary

Steps are listed in the order they run.

| Step | Rows removed | Rows left |
|---|---:|---:|
| Source file | – | 32,503 |
| 1. Missing `valence` | 5,169 | 27,334 |
| 2. Zero `valence` | 1 | 27,333 |
| 3. Duplicate songs | 129 | 27,204 |
| 4. Fabricated rows | 2,980 | 24,224 |
| 5. Missing chart date | 1 | 24,223 |

The cleaned data covers songs that first charted from August 1958 to May 2021.

## 1. Missing valence (5,169 rows)

These songs have no Spotify audio features, so their mood can't be measured. The source file still gave
every one of them the mood label `balanced_acoustic_pop`, apparently as a default.

## 2. Zero valence (1 row)

"A Letter To An Angel" by Jimmy Clanton (1958) has a `valence` of exactly 0. Its `tempo` and
`danceability` are also 0, which points to a failed reading rather than a very sad song.

## 3. Duplicate songs (129 rows)

These rows repeated the `song_id` (title plus performer) of an earlier row. The first copy was kept.

- 109 were repeats of a genuine song, with the same track ID, peak position and first chart date.
  Most differed only in small ways, such as the Spotify popularity score.
- 20 were fabricated rows (see step 4) that reused a genuine song's title and performer. The genuine
  row came first in every case, so it is the one that was kept.

## 4. Fabricated rows (2,980 rows)

The source file contained 3,000 of these. Step 3 had already removed 20.

**How they were caught.** While checking the duplicates, two entries for "Adore You" by Harry Styles
disagreed on valence, peak position and chart dates, and one had an unusual track ID. Searching for
that ID pattern turned up the full set.

**Evidence**

- **Track IDs:** all 2,980 IDs use only the characters 0-9 and a-f. Real Spotify IDs also use g-z and
  A-Z. No other row in the cleaned data has an ID like this.
- **Dates:** they are exactly the rows that first charted after May 29, 2021. No row before that date
  has the ID pattern, and no row after it lacks the pattern.
- **Weekdays:** Billboard chart dates are Saturdays. Only 435 of the 2,980 start on a Saturday, about
  what random dates would give. Every dated song in the cleaned data starts on a Saturday.
- **Titles:** 1,290 have a numbered suffix, such as "Kill Bill (Version 1057)" by SZA.
- **Impossible history:** "Making the Bed" by Olivia Rodrigo is listed as charting in September 2021,
  but the song was released in September 2023.

**Rule used.** A row is removed if its track ID has the pattern above or it first charted after
May 31, 2021. Both conditions select the same rows.

**Why it matters.** Their audio features can't be trusted either. They made up 266 of the 3,147 songs
labeled `moody_melancholic`, and all of the data after May 2021.

## 5. Missing chart date (1 row)

"Have A Little Mercy" (performer listed as "4") has no chart dates, peak position or weeks on chart.
Without a date it can't be given a season or confirmed as charting by May 2021.
