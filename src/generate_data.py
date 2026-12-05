"""
Generate a SYNTHETIC survey dataset for the demo study.

Nothing here is real player data. The generator plants a few known effects
(e.g. mobile players find onboarding harder, combat-focused players struggle with
tutorial pacing) so the analysis step has something realistic to recover, and so
the pipeline can be validated against a known ground truth.
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N = 600
rng = np.random.default_rng(SEED)

SEGMENTS = ["Explorer", "Story-seeker", "Combat-optimizer", "Collector"]
SEG_P = [0.30, 0.25, 0.25, 0.20]
MOTIVES = ["exploration", "story", "combat", "collection", "social"]

# Mean motivation rating (1-5) per latent segment
SEG_MEANS = {
    "Explorer":         [4.5, 3.0, 2.8, 2.6, 2.4],
    "Story-seeker":     [3.0, 4.6, 2.4, 2.8, 2.6],
    "Combat-optimizer": [2.6, 2.4, 4.6, 3.0, 3.0],
    "Collector":        [2.8, 2.8, 3.0, 4.6, 3.2],
}

# Open-ended comment templates per theme (plus some vague, low-signal ones).
# Some templates deliberately avoid obvious keywords so a keyword baseline will miss them.
COMMENTS = {
    "tutorial_clarity": [
        "Took me ages to figure out where I was supposed to go next.",
        "I kept getting lost on what the game wanted from me.",
        "I didn't understand what the first quests wanted me to do.",
        "The tutorial popups came too fast and I forgot half of them.",
        "Not clear how character upgrades work, had to look it up online.",
        "Too many systems explained at once in the first hour.",
    ],
    "ui_controls": [
        "Everything is crammed together and hard to tap accurately.",
        "Moving around felt clunky with my thumbs.",
        "The menus feel cramped on my phone screen.",
        "Touch controls for climbing and gliding were fiddly.",
        "Buttons are tiny and I kept hitting the wrong one.",
        "Camera controls fought me during fights.",
    ],
    "pacing": [
        "I just wanted to get into the game already.",
        "Felt like I was watching more than playing for the first evening.",
        "The opening drags before I get to actually play.",
        "Too many unskippable cutscenes at the start.",
        "I wanted to explore but the story kept pulling me back on rails.",
        "Progression felt slow in the first few days.",
    ],
    "story_characters": [
        "The cast is lovable and I'm hooked on where it's going.",
        "Great writing, I teared up at the first chapter.",
        "I love the characters and want to know more about their backstories.",
        "The story hook was strong and made me keep playing.",
        "Character writing is the best part so far.",
        "Voice acting and dialogue pulled me in.",
    ],
    "combat_difficulty": [
        "Winning felt effortless, no challenge at all.",
        "Got stomped out of nowhere and had no idea what went wrong.",
        "Early fights are too easy to feel rewarding.",
        "Boss difficulty spiked suddenly with no warning.",
        "I couldn't tell why I lost the first elite fight.",
        "Combat is fun but team building advice is missing.",
    ],
    "performance_technical": [
        "Runs choppy on my device after a while.",
        "Waiting forever between zones.",
        "My phone gets hot and the frame rate drops in cities.",
        "Loading times between areas are too long.",
        "Game crashed twice during the first session.",
        "Download size was huge for what I got up front.",
    ],
    "monetization": [
        "Honestly can't tell what's worth paying for.",
        "Felt nudged to open my wallet early.",
        "Not sure what the pull rates really mean for me.",
        "The shop popups felt pushy in the first week.",
        "I'm worried about spending too much chasing one character.",
        "Starter bundles seem decent but the value wasn't clear.",
    ],
    "other_vague": [
        "It's fine I guess.",
        "Pretty good overall.",
        "Not sure yet, still trying it out.",
        "Looks nice.",
    ],
}
THEMES = list(COMMENTS)

# Which themes each segment tends to mention (order matches THEMES; sums to 1)
SEG_THEME_P = {
    "Explorer":         [0.12, 0.10, 0.28, 0.05, 0.05, 0.20, 0.05, 0.15],
    "Story-seeker":     [0.12, 0.05, 0.22, 0.31, 0.03, 0.10, 0.07, 0.10],
    "Combat-optimizer": [0.22, 0.12, 0.05, 0.03, 0.34, 0.08, 0.06, 0.10],
    "Collector":        [0.14, 0.10, 0.08, 0.10, 0.06, 0.12, 0.25, 0.15],
}


def likert(mean: float, sd: float = 0.7) -> int:
    return int(np.clip(round(rng.normal(mean, sd)), 1, 5))


def main(out: str = "data/survey_synthetic.csv") -> None:
    rows = []
    for i in range(N):
        seg = str(rng.choice(SEGMENTS, p=SEG_P))
        motives = [likert(m) for m in SEG_MEANS[seg]]
        platform = str(rng.choice(["Mobile", "PC", "Console"], p=[0.50, 0.38, 0.12]))
        region = str(rng.choice(["North America", "Europe", "SE Asia", "Japan/Korea"],
                                p=[0.35, 0.25, 0.25, 0.15]))
        weeks = int(rng.integers(1, 9))

        # Planted effects on onboarding satisfaction (1-5)
        base = 3.9
        if platform == "Mobile":
            base -= 0.55
        if seg == "Combat-optimizer":
            base -= 0.25
        if seg == "Story-seeker":
            base += 0.15
        onboarding = likert(base, 0.9)
        tutorial = likert(base - 0.1, 0.9)

        # Likelihood-to-recommend (0-10) is driven by onboarding experience
        ltr = int(np.clip(round(rng.normal(4.0 + 1.1 * onboarding, 1.6)), 0, 10))
        churn_intent = likert(4.2 - 0.55 * onboarding + 0.6, 0.9)

        theme = str(rng.choice(THEMES, p=SEG_THEME_P[seg]))
        if platform == "Mobile" and rng.random() < 0.25:
            theme = "ui_controls"
        text = str(rng.choice(COMMENTS[theme]))

        rows.append(dict(
            respondent_id=f"R{i + 1:04d}", latent_segment=seg, platform=platform,
            region=region, weeks_played=weeks,
            **{f"motive_{m}": v for m, v in zip(MOTIVES, motives)},
            onboarding_satisfaction=onboarding, tutorial_clarity=tutorial,
            likelihood_to_recommend=ltr, churn_intent=churn_intent,
            open_feedback=text, true_theme=theme,
        ))

    df = pd.DataFrame(rows)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"Wrote {len(df)} synthetic responses -> {out}")


if __name__ == "__main__":
    main()
