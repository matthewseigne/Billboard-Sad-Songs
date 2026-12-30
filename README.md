# Billboard Sad Songs

Have hit songs become sadder? This project looks at 24,223 songs that first charted on the Billboard
Hot 100 between August 1958 and May 2021, using Spotify's *valence* score: a rating from 0 (sounds
sad) to 1 (sounds happy) that Spotify's model gives to a song's audio.

## Main findings

- **Hits have sounded sadder since the 1990s.** Average valence stayed near 0.66 from 1958 through the
  1980s, then fell to 0.58 in the 1990s and 0.48 in the 2010s.
- **Most of the first drop happened in four years.** Valence went from 0.67 in 1987 to 0.59 in 1991.
- **It happened within genres.** Rock, R&B, country, hip-hop and pop all scored lower in the 1990s than
  in the 1980s. The rise of hip-hop does not explain the drop.
- **Season barely matters.** It explains about 0.09% of the variation in valence, compared with 9.8%
  for decade.

## Valence by decade

![Bar chart of average valence by decade](valence_by_decade.png)

Songs that reached the top 10 show the 1990s drop too, from 0.65 to 0.56. Their path afterward is less
steady, with a small rise to 0.58 in the 2000s before falling to 0.52 in the 2010s.

![Bar chart of average valence by decade for top 10 hits](valence_by_decade_top10.png)

## What changed in the 1990s?

**Genre.** I sorted songs into broad genres using Spotify's artist tags, then split the 0.079 drop
between the 1980s and 1990s into two parts: a changing mix of genres, and change within each genre.

| Genre | Share, 1980s | Share, 1990s | Valence, 1980s | Valence, 1990s |
|---|---:|---:|---:|---:|
| Rock | 56% | 31% | 0.65 | 0.55 |
| R&B | 19% | 12% | 0.68 | 0.55 |
| Country | 8% | 8% | 0.62 | 0.51 |
| Pop | 6% | 13% | 0.69 | 0.64 |
| Hip-hop | 2% | 24% | 0.71 | 0.61 |

*Songs with other tags or no tags are not shown.*

Change within genres accounts for the whole drop. The shift in genre mix pushed valence very slightly
*up*, partly because hip-hop scored above average. This held for three ways of assigning genres.

**Type of song.** Very happy songs (valence of 0.8 or more) fell from 34% to 20% of the chart. Sad
songs (valence below 0.4) with energy of 0.5 or more rose from 7% to 12%, while quieter sad songs rose
only from 10% to 12%.

**Louder production.** Valence is a model's score of the audio, not a person's opinion. Records were
mastered louder in the 1990s, which could have lowered scores without the music being sadder.

![Line charts of yearly valence and loudness, 1980 to 2000](valence_by_year.png)

The timing does not fit loudness as the main cause. From 1987 to 1991, valence fell by 0.078 while
loudness barely moved (+0.1 dB). From 1991 to 2000, loudness rose by 3.4 dB while valence fell by only
0.028. Louder songs also score slightly *higher* on valence than quieter songs from the same year.

Production can't be ruled out, though. Among songs with similar energy, louder ones score lower, and
holding both energy and loudness constant shrinks the 1990s drop from 0.079 to 0.053. The data also has
no direct measure of compression or other changes in recording style.

These results describe what changed. They do not show why.

## Valence by season

![Bar chart of average valence by season](valence_by_season.png)

Seasons differ by a statistically significant amount, F(3, 24219) = 7.05, p < .001, but the effect is
negligible (η² = 0.0009). Summer songs score highest (0.613) and fall songs lowest (0.595).

## Data cleaning

The data comes from
[Billboard Hot 100 & Spotify Audio Features](https://www.kaggle.com/datasets/luthfimuthathohirin/billboard-hot-100-spotify-audio-features)
on Kaggle, by luthfimuthathohirin (license: CC0, public domain). The source file has 32,503 rows.

| Step | Rows removed | Rows left |
|---|---:|---:|
| Missing valence | 5,169 | 27,334 |
| Valence of exactly 0 (failed reading) | 1 | 27,333 |
| Duplicate songs | 129 | 27,204 |
| Fabricated rows | 2,980 | 24,224 |
| Missing chart date | 1 | 24,223 |

The fabricated rows had track IDs that don't match Spotify's format, and most had chart dates that
weren't Saturdays. They made up all of the data after May 2021. [DATA_CLEANING_NOTES.md](DATA_CLEANING_NOTES.md)
explains each step and the evidence.

## Limitations

- **Valence measures sound, not lyrics.** A cheerful-sounding song with sad words scores as happy.
- **The missing songs were not random.** Songs without valence were smaller hits, especially before
  1990. Adjusting for peak position changes each decade's average by less than 0.005, and the missing
  songs can't plausibly account for the 1990s drop.
- **The first and last bars are partial decades** (1958–59 and 2020–21), and about 35% of their songs
  had no valence score.
- **Genres are approximate.** Spotify's tags describe the artist, not the song.
- **Audio may not match the original release.** Spotify may have scored a later remaster, which could
  affect loudness in particular.

## Next steps

- **Lyrics:** score the sentiment of the lyrics to see whether the words became sadder along with the
  sound.

## Reproduce the results

```bash
pip install pandas scipy statsmodels matplotlib
python analysis_genre.py
```

Run any script below the same way. The analysis scripts save their output in [results/](results/).

| Script | What it does |
|---|---|
| `load_data.py` | Loads and cleans the data |
| `analysis_genre.py` | Splits the 1990s drop by genre |
| `check_missing.py` | Compares the songs without valence to those kept |
| `analysis_loudness.py` | Tests loudness as an explanation |
| `analysis_season.py` | Runs the season ANOVA |
| `plot_valence_by_*.py` | Draw the charts |

Built with help from Claude Code; analysis decisions and verification are my own.
