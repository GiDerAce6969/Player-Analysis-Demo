# Early-Experience Study: Findings & Recommendations
*Generated 2026-12-05 by `src/analyze.py`. n = 600.*

> **Demo notice:** this report is produced from **synthetic data** created by `src/generate_data.py`
> to demonstrate a research workflow. It says nothing about any real game or real players.

## TL;DR
1. Overall likelihood-to-recommend is **NPS +21** (95% CI +14 to +27). Onboarding satisfaction and churn intent move together in the expected direction: happier onboarding, lower stated intent to leave (Spearman ρ = -0.46, p < .001). This is a correlation, so it flags onboarding as a priority to investigate, not a proven cause of churn.
2. **Platform shows a gap.** Mobile players rate onboarding lower than PC players (3.37 vs 3.85; Mann-Whitney p < .001, rank-biserial r = -0.28). The gap is small to moderate in size but statistically reliable. (Console excluded from this comparison: n = 54.)
3. **Different player types talk about different things.** Feedback themes differ by segment (χ²(18) = 162.0, p < .001, Cramér's V = 0.39), so one blanket fix is unlikely to serve every player type.

## Method
- **Instrument:** online survey (`instruments/survey.md`) with 5 motivation items, onboarding/tutorial satisfaction, likelihood-to-recommend (0-10), churn intent, and one open-ended question.
- **Segmentation:** k-means on standardized motivation ratings; k = 4 chosen by silhouette score. Segments are named after their highest relative motivation.
- **Open-ended coding:** comments coded with the `rules` coder; agreement with the hand-coded validation sample of 120: Cohen's κ = 0.58 (63% raw agreement). See `reports/coding_validation.md`.
- **Statistics:** ratings are ordinal, so non-parametric tests (Mann-Whitney U, Kruskal-Wallis, Spearman). Effect sizes and bootstrap CIs are reported alongside p-values.

## Player segments
| Segment | n (share) | Onboarding (1-5) | NPS [95% CI] | Churn intent (1-5) |
|---|---|---|---|---|
| Explorer | 171 (28%) | 3.55 | +20 [+8, +32] | 2.80 |
| Collector | 145 (24%) | 3.68 | +17 [+5, +29] | 2.70 |
| Combat-optimizer | 145 (24%) | 3.41 | +19 [+6, +31] | 2.94 |
| Story-seeker | 139 (23%) | 3.80 | +27 [+14, +40] | 2.70 |

![NPS by segment](figures/nps_by_segment.png)

Onboarding satisfaction differs across segments (Kruskal-Wallis H = 14.6, p = 0.002, ε² = 0.024) but the effect is small, so segment alone does not tell us who is struggling most.

> Validation note: because this dataset is synthetic, the recovered segments can be compared to the generator's hidden ground truth. Adjusted Rand Index = 0.68 (1.0 = perfect recovery).

## What each segment talks about
Most frequent substantive theme per segment (themes include positive comments, e.g. praise for characters).
- **Collector**: UI / controls (27% of their coded comments)
- **Combat-optimizer**: combat difficulty (49% of their coded comments)
- **Explorer**: pacing (26% of their coded comments)
- **Story-seeker**: story & characters (32% of their coded comments)

![Themes by segment](figures/themes_by_segment.png)

## Platform gap
![Onboarding by platform](figures/onboarding_by_platform.png)

## Recommendations
| # | Recommendation | Evidence | Confidence |
|---|---|---|---|
| 1 | Audit the mobile onboarding flow first (menu density, touch targets, camera controls in combat). | Mobile vs PC gap in onboarding satisfaction; UI / controls is 30% of mobile comments vs 10% elsewhere. | Medium |
| 2 | Test early-game emphasis by player type (e.g. combat guidance for Combat-optimizers, lighter story gating for Explorers). | Feedback themes differ significantly by segment. | Medium (survey only) |
| 3 | Follow up with 8-10 moderated mobile sessions to see *where* in the first hour players stall. | Survey tells us *what* and *how many*, not *why*. | n/a (next step) |

## Limitations
- Synthetic data: effects were planted by design, so real data will be noisier.
- Self-reported satisfaction and intent are not behavior. Next step is to triangulate with telemetry (D1/D7 retention, tutorial completion, time-to-first-fight).
- Segment names are interpretive labels, not ground truth. Validate with qualitative sessions before using them in planning.
- Many tests were run without multiplicity correction; treat results as exploratory and confirm the important ones.
- Single-theme coding per comment simplifies reality; real comments often mention several issues.
