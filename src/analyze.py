"""
Analysis pipeline for the demo study:
"What is getting in the way of a new player's first two weeks, and does it differ by player type?"

Steps
  1. Segment players by motivation profile (k-means, k chosen via silhouette score)
  2. Test group differences with non-parametric tests (survey ratings are ordinal)
  3. Report effect sizes and confidence intervals, not just p-values
  4. Draw charts and write a stakeholder-ready markdown report

Usage:  python src/analyze.py [--data data/survey_synthetic.csv]
"""
import argparse
import json
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

MOTIVE_COLS = ["motive_exploration", "motive_story", "motive_combat",
               "motive_collection", "motive_social"]
MOTIVE_TO_LABEL = {
    "motive_exploration": "Explorer",
    "motive_story": "Story-seeker",
    "motive_combat": "Combat-optimizer",
    "motive_collection": "Collector",
    "motive_social": "Social player",
}
FIG_DIR = Path("reports/figures")
RNG = np.random.default_rng(7)


# ---------- helpers ----------
def nps_score(series: pd.Series) -> float:
    """Net Promoter Score from a 0-10 likelihood-to-recommend item (% promoters - % detractors)."""
    return 100 * ((series >= 9).mean() - (series <= 6).mean())


def bootstrap_ci(series: pd.Series, stat_fn, n_boot: int = 2000, alpha: float = 0.05):
    vals = series.to_numpy()
    boots = [stat_fn(pd.Series(RNG.choice(vals, size=len(vals), replace=True))) for _ in range(n_boot)]
    return np.percentile(boots, [100 * alpha / 2, 100 * (1 - alpha / 2)])


def rank_biserial(x, y) -> float:
    """Effect size for Mann-Whitney U. Range -1..1; sign shows which group tends to score higher."""
    u, _ = stats.mannwhitneyu(x, y, alternative="two-sided")
    return 2 * u / (len(x) * len(y)) - 1


def epsilon_squared(h: float, n: int) -> float:
    """Effect size for Kruskal-Wallis H."""
    return h / (n - 1)


def cramers_v(table: pd.DataFrame) -> float:
    chi2 = stats.chi2_contingency(table)[0]
    n = table.to_numpy().sum()
    return float(np.sqrt(chi2 / (n * (min(table.shape) - 1))))


def p_fmt(p: float) -> str:
    return "< .001" if p < 0.001 else f"= {p:.3f}"


# ---------- step 1: segmentation ----------
def segment(df: pd.DataFrame):
    X = StandardScaler().fit_transform(df[MOTIVE_COLS])
    sil = {}
    for k in range(2, 7):
        labels = KMeans(n_clusters=k, n_init=20, random_state=0).fit_predict(X)
        sil[k] = silhouette_score(X, labels)
    best_k = max(sil, key=sil.get)
    km = KMeans(n_clusters=best_k, n_init=20, random_state=0).fit(X)
    df = df.copy()
    df["cluster"] = km.labels_

    # Name each cluster after its highest-scoring motivation (relative to the sample mean)
    centers = df.groupby("cluster")[MOTIVE_COLS].mean() - df[MOTIVE_COLS].mean()
    names = {c: MOTIVE_TO_LABEL[centers.loc[c].idxmax()] for c in centers.index}
    df["segment"] = df["cluster"].map(names)
    return df, sil, best_k


# ---------- step 2/3: analysis ----------
def run_analysis(df: pd.DataFrame) -> dict:
    out = {"n": len(df)}

    # Segment sizes + NPS with bootstrap CI
    seg_tbl = []
    for seg, g in df.groupby("segment"):
        lo, hi = bootstrap_ci(g["likelihood_to_recommend"], nps_score)
        seg_tbl.append(dict(segment=seg, n=len(g), share=len(g) / len(df),
                            onboarding_mean=g["onboarding_satisfaction"].mean(),
                            nps=nps_score(g["likelihood_to_recommend"]), nps_lo=lo, nps_hi=hi,
                            churn_intent=g["churn_intent"].mean()))
    out["segments"] = pd.DataFrame(seg_tbl).sort_values("n", ascending=False).reset_index(drop=True)
    lo, hi = bootstrap_ci(df["likelihood_to_recommend"], nps_score)
    out["overall_nps"] = (nps_score(df["likelihood_to_recommend"]), lo, hi)

    # Platform difference in onboarding satisfaction (Mobile vs PC)
    mob = df.loc[df.platform == "Mobile", "onboarding_satisfaction"]
    pc = df.loc[df.platform == "PC", "onboarding_satisfaction"]
    u, p = stats.mannwhitneyu(mob, pc, alternative="two-sided")
    out["platform"] = dict(mob_mean=mob.mean(), pc_mean=pc.mean(), n_mob=len(mob), n_pc=len(pc),
                           U=u, p=p, r=rank_biserial(mob, pc))

    # Segment difference in onboarding satisfaction
    groups = [g["onboarding_satisfaction"].to_numpy() for _, g in df.groupby("segment")]
    h, p = stats.kruskal(*groups)
    out["seg_onboarding"] = dict(H=h, p=p, eps2=epsilon_squared(h, len(df)))

    # Does onboarding experience predict churn intent? (Spearman)
    rho, p = stats.spearmanr(df["onboarding_satisfaction"], df["churn_intent"])
    out["onb_churn"] = dict(rho=rho, p=p)

    # Do segments differ in what they complain about? (chi-square, excluding vague comments)
    cod = df[df["theme"].notna() & (df["theme"] != "other_vague")]
    tbl = pd.crosstab(cod["segment"], cod["theme"])
    chi2, p, dof, _ = stats.chi2_contingency(tbl)
    out["theme_by_segment"] = dict(table=tbl, chi2=chi2, p=p, dof=dof, v=cramers_v(tbl), n=len(cod))

    # Share of substantive comments about UI/controls: mobile vs everyone else
    is_mob = cod["platform"] == "Mobile"
    out["ui_share"] = dict(mobile=(cod.loc[is_mob, "theme"] == "ui_controls").mean(),
                           other=(cod.loc[~is_mob, "theme"] == "ui_controls").mean(),
                           n_mobile=int(is_mob.sum()), n_other=int((~is_mob).sum()))

    # Top theme per segment (share of that segment's substantive comments)
    share = tbl.div(tbl.sum(axis=1), axis=0)
    out["top_theme"] = {seg: (share.loc[seg].idxmax(), share.loc[seg].max()) for seg in share.index}
    out["overall_theme_share"] = (tbl.sum() / tbl.sum().sum()).sort_values(ascending=False)
    return out


# ---------- charts ----------
def make_charts(df: pd.DataFrame, res: dict, sil: dict) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

    # 1. NPS by segment with CI
    seg = res["segments"].sort_values("nps")
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.barh(seg["segment"], seg["nps"], color="#4C6EF5")
    ax.errorbar(seg["nps"], seg["segment"], xerr=[seg["nps"] - seg["nps_lo"], seg["nps_hi"] - seg["nps"]],
                fmt="none", ecolor="black", capsize=3, lw=1)
    ax.axvline(0, color="grey", lw=0.8)
    ax.set_xlabel("NPS (95% bootstrap CI)")
    ax.set_title("Likelihood to recommend by player segment")
    fig.tight_layout(); fig.savefig(FIG_DIR / "nps_by_segment.png", dpi=160); plt.close(fig)

    # 2. Onboarding satisfaction distribution by platform
    fig, ax = plt.subplots(figsize=(7, 3.6))
    plats = ["Mobile", "PC", "Console"]
    width = 0.27
    for i, pl in enumerate(plats):
        d = df.loc[df.platform == pl, "onboarding_satisfaction"].value_counts(normalize=True).reindex(range(1, 6), fill_value=0)
        ax.bar(np.arange(1, 6) + (i - 1) * width, 100 * d.values, width, label=f"{pl} (n={int((df.platform == pl).sum())})")
    ax.set_xlabel("Onboarding satisfaction (1 = very poor, 5 = excellent)")
    ax.set_ylabel("% of platform group")
    ax.set_title("Onboarding satisfaction by platform")
    ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig(FIG_DIR / "onboarding_by_platform.png", dpi=160); plt.close(fig)

    # 3. Themes by segment (heatmap of row-% )
    tbl = res["theme_by_segment"]["table"]
    pct = 100 * tbl.div(tbl.sum(axis=1), axis=0)
    fig, ax = plt.subplots(figsize=(8, 3.6))
    im = ax.imshow(pct.values, cmap="Blues", aspect="auto")
    ax.set_xticks(range(len(pct.columns))); ax.set_xticklabels(pct.columns, rotation=30, ha="right")
    ax.set_yticks(range(len(pct.index))); ax.set_yticklabels(pct.index)
    for i in range(pct.shape[0]):
        for j in range(pct.shape[1]):
            ax.text(j, i, f"{pct.values[i, j]:.0f}", ha="center", va="center",
                    color="white" if pct.values[i, j] > 30 else "black", fontsize=9)
    ax.set_title("What each segment talks about (% of segment's coded comments)")
    fig.colorbar(im, ax=ax, fraction=0.03)
    fig.tight_layout(); fig.savefig(FIG_DIR / "themes_by_segment.png", dpi=160); plt.close(fig)

    # 4. Silhouette scores (shows how k was chosen)
    fig, ax = plt.subplots(figsize=(4.5, 3))
    ax.plot(list(sil), list(sil.values()), marker="o")
    ax.set_xlabel("k (number of segments)"); ax.set_ylabel("Silhouette score")
    ax.set_title("Choosing the number of segments")
    fig.tight_layout(); fig.savefig(FIG_DIR / "silhouette.png", dpi=160); plt.close(fig)


# ---------- report ----------
THEME_LABEL = {
    "tutorial_clarity": "tutorial clarity", "ui_controls": "UI / controls", "pacing": "pacing",
    "story_characters": "story & characters", "combat_difficulty": "combat difficulty",
    "performance_technical": "performance / technical", "monetization": "monetization clarity",
}


def write_report(df: pd.DataFrame, res: dict, best_k: int, ari: float | None, path: Path,
                 coding: dict | None = None) -> None:
    pf, so, oc, ts = res["platform"], res["seg_onboarding"], res["onb_churn"], res["theme_by_segment"]
    nps, lo, hi = res["overall_nps"]
    seg_rows = "\n".join(
        f"| {r.segment} | {r.n} ({r.share:.0%}) | {r.onboarding_mean:.2f} | {r.nps:+.0f} [{r.nps_lo:+.0f}, {r.nps_hi:+.0f}] | {r.churn_intent:.2f} |"
        for r in res["segments"].itertuples())
    top_lines = "\n".join(
        f"- **{seg}**: {THEME_LABEL.get(t, t)} ({s:.0%} of their coded comments)"
        for seg, (t, s) in res["top_theme"].items())

    ui = res["ui_share"]
    if coding:
        coding_line = (f"comments coded with the `{coding['method']}` coder; agreement with the hand-coded validation "
                       f"sample of {coding['sample']}: Cohen's κ = {coding['kappa']:.2f} ({coding['agreement']:.0%} raw agreement). "
                       f"See `reports/coding_validation.md`.")
    else:
        coding_line = "comments coded with `src/code_feedback.py` (reliability not recorded)."
    mobile_sig = pf["p"] < 0.05
    mobile_dir = "lower" if pf["mob_mean"] < pf["pc_mean"] else "higher"
    ari_line = (f"\n> Validation note: because this dataset is synthetic, the recovered segments can be compared to the "
                f"generator's hidden ground truth. Adjusted Rand Index = {ari:.2f} (1.0 = perfect recovery).\n") if ari is not None else ""

    md = f"""# Early-Experience Study: Findings & Recommendations
*Generated {date.today().isoformat()} by `src/analyze.py`. n = {res['n']}.*

> **Demo notice:** this report is produced from **synthetic data** created by `src/generate_data.py`
> to demonstrate a research workflow. It says nothing about any real game or real players.

## TL;DR
1. Overall likelihood-to-recommend is **NPS {nps:+.0f}** (95% CI {lo:+.0f} to {hi:+.0f}). Onboarding satisfaction and churn intent move together in the expected direction: happier onboarding, lower stated intent to leave (Spearman ρ = {oc['rho']:.2f}, p {p_fmt(oc['p'])}). This is a correlation, so it flags onboarding as a priority to investigate, not a proven cause of churn.
2. **Platform shows a gap.** Mobile players rate onboarding {mobile_dir} than PC players ({pf['mob_mean']:.2f} vs {pf['pc_mean']:.2f}; Mann-Whitney p {p_fmt(pf['p'])}, rank-biserial r = {pf['r']:.2f}). {"The gap is small to moderate in size but statistically reliable." if mobile_sig else "The gap is not statistically reliable at this sample size."} (Console excluded from this comparison: n = {int((df.platform == 'Console').sum())}.)
3. **Different player types talk about different things.** Feedback themes differ by segment (χ²({ts['dof']}) = {ts['chi2']:.1f}, p {p_fmt(ts['p'])}, Cramér's V = {ts['v']:.2f}), so one blanket fix is unlikely to serve every player type.

## Method
- **Instrument:** online survey (`instruments/survey.md`) with 5 motivation items, onboarding/tutorial satisfaction, likelihood-to-recommend (0-10), churn intent, and one open-ended question.
- **Segmentation:** k-means on standardized motivation ratings; k = {best_k} chosen by silhouette score. Segments are named after their highest relative motivation.
- **Open-ended coding:** {coding_line}
- **Statistics:** ratings are ordinal, so non-parametric tests (Mann-Whitney U, Kruskal-Wallis, Spearman). Effect sizes and bootstrap CIs are reported alongside p-values.

## Player segments
| Segment | n (share) | Onboarding (1-5) | NPS [95% CI] | Churn intent (1-5) |
|---|---|---|---|---|
{seg_rows}

![NPS by segment](figures/nps_by_segment.png)

Onboarding satisfaction differs across segments (Kruskal-Wallis H = {so['H']:.1f}, p {p_fmt(so['p'])}, ε² = {so['eps2']:.3f}) but the effect is {"small" if so['eps2'] < 0.06 else "moderate"}, so segment alone does not tell us who is struggling most.
{ari_line}
## What each segment talks about
Most frequent substantive theme per segment (themes include positive comments, e.g. praise for characters).
{top_lines}

![Themes by segment](figures/themes_by_segment.png)

## Platform gap
![Onboarding by platform](figures/onboarding_by_platform.png)

## Recommendations
| # | Recommendation | Evidence | Confidence |
|---|---|---|---|
| 1 | Audit the mobile onboarding flow first (menu density, touch targets, camera controls in combat). | Mobile vs PC gap in onboarding satisfaction; UI / controls is {ui['mobile']:.0%} of mobile comments vs {ui['other']:.0%} elsewhere. | {"Medium" if mobile_sig else "Low"} |
| 2 | Test early-game emphasis by player type (e.g. combat guidance for Combat-optimizers, lighter story gating for Explorers). | Feedback themes differ significantly by segment. | Medium (survey only) |
| 3 | Follow up with 8-10 moderated mobile sessions to see *where* in the first hour players stall. | Survey tells us *what* and *how many*, not *why*. | n/a (next step) |

## Limitations
- Synthetic data: effects were planted by design, so real data will be noisier.
- Self-reported satisfaction and intent are not behavior. Next step is to triangulate with telemetry (D1/D7 retention, tutorial completion, time-to-first-fight).
- Segment names are interpretive labels, not ground truth. Validate with qualitative sessions before using them in planning.
- Many tests were run without multiplicity correction; treat results as exploratory and confirm the important ones.
- Single-theme coding per comment simplifies reality; real comments often mention several issues.
"""
    path.write_text(md, encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/survey_synthetic.csv")
    ap.add_argument("--coded", default="data/survey_coded.csv",
                    help="Output of code_feedback.py (adds a 'theme' column). Falls back to true_theme if missing.")
    args = ap.parse_args()

    df = pd.read_csv(args.data)
    if Path(args.coded).exists():
        coded = pd.read_csv(args.coded)[["respondent_id", "theme"]]
        df = df.merge(coded, on="respondent_id", how="left")
        print(f"Using coded themes from {args.coded}")
    else:
        df["theme"] = df["true_theme"]
        print("No coded file found; using true_theme (run code_feedback.py first for the full workflow).")

    df, sil, best_k = segment(df)
    ari = adjusted_rand_score(df["latent_segment"], df["segment"]) if "latent_segment" in df else None
    res = run_analysis(df)
    make_charts(df, res, sil)
    metrics = Path("data/coding_metrics.json")
    coding = json.loads(metrics.read_text()) if metrics.exists() else None
    write_report(df, res, best_k, ari, Path("reports/findings_report.md"), coding)
    print(f"k={best_k} (silhouette {sil[best_k]:.2f}); ARI vs ground truth: {ari:.2f}")
    print("Wrote reports/findings_report.md and reports/figures/*.png")


if __name__ == "__main__":
    main()
