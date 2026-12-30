"""One-way ANOVA of valence across seasons, with effect sizes."""
from itertools import combinations

from scipy import stats

from load_data import load_data
from report import save_report

SEASONS = ["Winter", "Spring", "Summer", "Fall"]


def eta_squared(df, by):
    """Share of the variation in valence explained by a grouping."""
    grand_mean = df["valence"].mean()
    group_mean = df.groupby(by)["valence"].transform("mean")
    return ((group_mean - grand_mean) ** 2).sum() / ((df["valence"] - grand_mean) ** 2).sum()


def main():
    df = load_data()
    groups = [df.loc[df["season"] == s, "valence"] for s in SEASONS]
    k, n = len(groups), len(df)
    f, p = stats.f_oneway(*groups)
    omega = (k - 1) * (f - 1) / ((k - 1) * (f - 1) + n)
    print(f"One-way ANOVA: F({k - 1}, {n - k}) = {f:.2f}, p = {p:.2g}")
    print(f"Eta squared = {eta_squared(df, 'season'):.4f}, omega squared = {omega:.4f}")
    print(f"Levene's test for equal spread: p = {stats.levene(*groups).pvalue:.2f}")
    print(f"Kruskal-Wallis: p = {stats.kruskal(*groups).pvalue:.2g}")

    print("\nTukey HSD: difference in mean valence, adjusted p")
    tukey = stats.tukey_hsd(*groups)
    for i, j in combinations(range(k), 2):
        print(f"{SEASONS[i]} - {SEASONS[j]}: {tukey.statistic[i, j]:+.3f}, p = {tukey.pvalue[i, j]:.2g}")

    decade = df["first_week"].dt.year // 10 * 10
    print(f"\nFor comparison, decade: eta squared = {eta_squared(df, decade):.3f}")


if __name__ == "__main__":
    save_report(main, "season_anova.txt")
