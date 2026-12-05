# Survey Instrument: New-Player Early Experience

*Fielding time: ~6 minutes. Variables in `code` format map to columns in `data/survey_synthetic.csv`.*

## Consent and screener
> This survey asks about your experience with [GAME]. It takes about 6 minutes. Participation is voluntary, you can
> stop at any time, and your answers are reported only in aggregate. Do you agree to take part? (Yes / No)

- **S1.** Are you 18 or older? (Yes / No) → *No ends the survey.*
- **S2.** How many weeks ago did you start playing [GAME]? (Less than 1 / 1-2 / 3-4 / 5-8 / More than 8) → *More than 8 ends the survey (outside target window).* `weeks_played`
- **S3.** Which platform do you play on most? (Mobile / PC / Console) `platform`
- **S4.** Which region are you in? `region`

## Section A: What you enjoy in games
*Prompt: "Thinking about games in general, how much do you enjoy each of the following?" (1 = not at all, 5 = very much)*

| Item | Wording | Variable |
|---|---|---|
| A1 | Exploring the world and finding hidden things | `motive_exploration` |
| A2 | Following a story and getting to know characters | `motive_story` |
| A3 | Mastering combat and optimizing team builds | `motive_combat` |
| A4 | Collecting characters, items and achievements | `motive_collection` |
| A5 | Playing and chatting with friends | `motive_social` |

*Design note: each item asks about one thing only (no double-barreled wording). Item order is randomized.*

## Section B: Your first weeks with [GAME]
- **B1.** Overall, how satisfied are you with your first hours playing? (1 = very dissatisfied … 5 = very satisfied) `onboarding_satisfaction`
- **B2.** How clear was the game at explaining what to do and how its systems work? (1 = not at all clear … 5 = completely clear) `tutorial_clarity`
- **B3.** How likely are you to recommend [GAME] to a friend who enjoys similar games? (0 = not at all likely … 10 = extremely likely) `likelihood_to_recommend`
- **B4.** How likely are you to stop playing in the next month? (1 = very unlikely … 5 = very likely) `churn_intent`

*Design note: B1 and B2 are asked separately because satisfaction with the experience and clarity of instruction are different constructs. B3 follows the standard likelihood-to-recommend format so scores can be benchmarked.*

## Section C: In your own words
- **C1.** (Optional) What is the one thing that would most improve your first weeks with [GAME]? Please be as specific as you can. `open_feedback`

*Design note: C1 is optional and phrased neutrally. It does not presuppose a problem, and it asks for one thing to keep answers codable.*

## Question-design checklist (applied to every item)
- [ ] One concept per question
- [ ] No leading or loaded words ("amazing", "frustrating")
- [ ] Balanced, labeled scale endpoints
- [ ] Every item maps to a research question (RQ1-RQ4 in the research plan) and an analysis
- [ ] Piloted with 3-5 people; wording changes logged
- [ ] Translated versions back-translated by a second person before fielding
