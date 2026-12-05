# Research Plan: New-Player Early Experience Study

**Status:** demo plan for a fictional study. **Owner:** Lim Sean Shen **Version:** 1.0

## 1. Business context and decision
A (fictional) open-world action RPG is preparing a major update and a marketing push. Product leads want to know
whether the first two weeks of play are losing players, and what to fix first.

**Decision this research informs:** which onboarding improvements get prioritized for the next two sprints.
If the research can't change that decision, we shouldn't run it.

## 2. Research questions
| # | Question | Type |
|---|---|---|
| RQ1 | What types of players are entering the game, and how do their motivations differ? | Descriptive / segmentation |
| RQ2 | How satisfied are new players with onboarding, and does this differ by platform or player type? | Comparative |
| RQ3 | What specific obstacles do players describe in the first two weeks? | Exploratory / qualitative |
| RQ4 | Is onboarding satisfaction associated with stated intent to leave? | Associational |

Out of scope: monetization optimization, endgame content, live-service events.

## 3. Method and rationale
Mixed methods, in sequence. Each method answers a different kind of question.

| Phase | Method | Why this method | Output |
|---|---|---|---|
| 1 | Online survey (n ≈ 600) | Needs numbers: sizes of groups, comparisons across platforms and player types | Quant tables, segments, themes |
| 2 | Open-ended coding | Surfaces obstacles we did not think to ask about | Coded themes with reliability check |
| 3 | 8-10 moderated sessions (first-hour walkthrough) | Survey shows *what* and *how many*; sessions show *where* and *why* | Friction map, video clips |
| 4 | Telemetry triangulation (if available) | Stated intent is not behavior | D1/D7 retention, tutorial completion |

Alternatives considered and rejected: A/B test first (we don't yet know what to test); focus groups (group dynamics
can mask dissent about difficulty and frustration).

## 4. Participants and sampling
- **Population:** players in their first 8 weeks, adults (18+). Screener checks age, weeks played, platform.
- **Recruitment:** in-game / community invite plus a panel top-up for under-represented platforms.
- **Known bias:** volunteer respondents skew more engaged. We will report this and compare respondent mix against telemetry where possible.
- **Sessions:** 8-10 players, balanced across platform and motivation segment, 45 minutes, incentive per local norms.

## 5. Instruments
`instruments/survey.md` and `instruments/interview_guide.md`. Both are piloted with 3-5 people before launch;
pilot feedback is logged and wording is revised before fielding.

## 6. Analysis plan (written before seeing data)
- Segment with k-means on motivation items; choose k by silhouette score *and* interpretability.
- Ordinal ratings: Mann-Whitney / Kruskal-Wallis / Spearman, with effect sizes and bootstrap CIs.
- Open-ended: codebook first, LLM- or rule-assisted coding, hand-code a random sample, report Cohen's κ, route low-confidence items to a human.
- Report effect sizes, not just p-values. State multiple-comparison caveats.

## 7. Stakeholders and communication
| Stakeholder | Cares about | How we keep them involved |
|---|---|---|
| Product / design leads | Which fixes to prioritize | Kickoff to agree on the decision; mid-study readout of survey topline |
| UX / UI team | Concrete friction points | Invited to observe sessions; clip reel |
| Marketing | Who the players are | Segment profiles with plain-language names |
| Shanghai research team | Methodological consistency across regions | Shared codebook and instruments; written async handoffs; overlap-hour sync; agreed translation + back-translation process |

## 8. Timeline (6 weeks)
| Week | Activity |
|---|---|
| 1 | Kickoff with stakeholders, finalize questions, draft instruments |
| 2 | Pilot survey (n = 5), revise, field survey |
| 3 | Survey closes; coding and analysis begin; recruit session participants |
| 4 | Moderated sessions |
| 5 | Synthesis, triangulation with telemetry |
| 6 | Report, readout, recommendations review |

## 9. Deliverables
1. One-page topline for leadership (3 findings, 3 recommendations).
2. Full report (`reports/findings_report.md` is the automated first draft).
3. Session highlight clips and a friction map.
4. Clean dataset and codebook for future waves.

## 10. Ethics and data handling
- Informed consent up front; participation is voluntary and can be stopped at any point.
- Adults only. Screener removes under-18 respondents.
- No personally identifying data in analysis files; respondent IDs only. Recordings stored with restricted access and deleted after the agreed period.
- LLM-assisted coding: only de-identified comment text is sent, and only to an approved provider under the company's data policy.

## 11. Risks
| Risk | Mitigation |
|---|---|
| Survey self-selection bias | Report respondent mix; weight or caveat |
| Self-report ≠ behavior | Triangulate with telemetry; don't present intent as retention |
| Automated coding errors | Validation sample, κ threshold, human review queue |
| Findings arrive after the decision | Share topline at week 3, not week 6 |
