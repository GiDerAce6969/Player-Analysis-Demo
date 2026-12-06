"""
Code open-ended survey comments into themes, and VALIDATE the coding before trusting it.

The workflow mirrors good practice for AI-assisted qualitative analysis:
  1. Write a codebook (themes + definitions) before coding anything.
  2. Code with a cheap rule-based baseline and/or an LLM.
  3. Hand-code a random sample and measure agreement (Cohen's kappa).
  4. Only use the automated codes if agreement is acceptable; send low-confidence items to a human.

Usage
  python src/code_feedback.py --method rules            # no API key needed
  python src/code_feedback.py --method llm              # needs DEEPSEEK_API_KEY (pip install openai)

IMPORTANT: in this demo the "human" labels are the generator's hidden `true_theme` column,
standing in for a hand-coded sample. In a real study you would code the validation sample yourself.
"""
import argparse
import json
import os
import re
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, cohen_kappa_score, confusion_matrix

CODEBOOK = {
    "tutorial_clarity": "Confusion about what to do or how systems work; tutorial too fast, too long or unclear.",
    "ui_controls": "Menus, buttons, touch/keyboard/controller controls, camera, screen-size problems.",
    "pacing": "Opening too slow, unskippable scenes, progression speed, feeling railroaded.",
    "story_characters": "Opinions about story, characters, writing or voice acting (positive or negative).",
    "combat_difficulty": "Combat feel, difficulty spikes, fights too easy/hard, unclear why they lost.",
    "performance_technical": "Frame rate, heat, loading, crashes, download size.",
    "monetization": "Pull rates, shop prompts, bundles, worry about spending, unclear value.",
    "other_vague": "Too vague or off-topic to assign a theme.",
}

KEYWORDS = {
    "tutorial_clarity": [r"tutorial", r"didn't understand", r"not clear", r"too many systems", r"explained"],
    "ui_controls": [r"menu", r"touch", r"button", r"camera", r"controls", r"cramped", r"screen"],
    "pacing": [r"drags", r"cutscene", r"\bslow\b", r"rails", r"progression"],
    "story_characters": [r"character", r"\bstory\b", r"voice", r"dialogue", r"backstor"],
    "combat_difficulty": [r"\bfights?\b", r"boss", r"combat", r"difficulty", r"elite"],
    "performance_technical": [r"frame rate", r"loading", r"crash", r"download", r"\bhot\b"],
    "monetization": [r"pull rates", r"\bshop\b", r"spending", r"bundle", r"\bvalue\b"],
}


def code_rules(text: str) -> tuple[str, float]:
    """Keyword baseline. Confidence = share of total keyword hits that belong to the winning theme."""
    t = text.lower()
    hits = {th: sum(bool(re.search(p, t)) for p in pats) for th, pats in KEYWORDS.items()}
    total = sum(hits.values())
    if total == 0:
        return "other_vague", 1.0
    best = max(hits, key=hits.get)
    return best, hits[best] / total


def code_llm(texts: list[str], batch: int = 25, retries: int = 2) -> list[tuple[str, float]]:
    """
    LLM coder using DeepSeek's OpenAI-compatible API.

    Model: `deepseek-flash`, the cheaper of the two models on the pricing page
    (https://api-docs.deepseek.com/quick_start/pricing/). Override with DEEPSEEK_MODEL.
    Thinking mode is switched off: classification doesn't need chain-of-thought, it costs
    more output tokens, and `temperature` is ignored while thinking is on.
    JSON mode (response_format=json_object) must return a top-level object, hence the {"results": [...]} wrapper.
    Per the docs, unparseable JSON comes back as blank content, so blank/invalid responses are retried.
    """
    from openai import OpenAI  # imported lazily so the rules path works without the package

    client = OpenAI(api_key=os.environ["DEEPSEEK_API_KEY"],
                    base_url=os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com"))
    model = os.environ.get("DEEPSEEK_MODEL", "deepseek-flash")
    codebook = "\n".join(f"- {k}: {v}" for k, v in CODEBOOK.items())
    system = (
        "You are a careful qualitative coder for game user research. Assign EACH numbered comment exactly one "
        "theme from the codebook. Use other_vague only when no theme applies. Output valid json only, in this "
        "format, with one entry per input comment:\n"
        '{"results": [{"id": 0, "theme": "pacing", "confidence": 0.85}, {"id": 1, "theme": "ui_controls", "confidence": 0.7}]}\n'
        "confidence is your certainty from 0 to 1.\n\n"
        f"Codebook:\n{codebook}"
    )

    def call(chunk: list[str]) -> dict:
        user = "\n".join(f"{j}: {t}" for j, t in enumerate(chunk))
        for attempt in range(retries + 1):
            resp = client.chat.completions.create(
                model=model,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                response_format={"type": "json_object"},
                max_tokens=2000,
                temperature=0,
                extra_body={"thinking": {"type": "disabled"}},
            )
            raw = (resp.choices[0].message.content or "").strip()
            if raw:  # blank content = model output wasn't valid JSON; retry
                try:
                    return {d["id"]: d for d in json.loads(raw)["results"]}
                except (json.JSONDecodeError, KeyError, TypeError):
                    pass
        return {}  # give up on this batch: every item falls back to other_vague / confidence 0 -> human review

    results: list[tuple[str, float]] = []
    for i in range(0, len(texts), batch):
        chunk = texts[i:i + batch]
        parsed = call(chunk)
        for j in range(len(chunk)):
            d = parsed.get(j, {"theme": "other_vague", "confidence": 0.0})
            theme = d.get("theme") if d.get("theme") in CODEBOOK else "other_vague"
            try:
                conf = float(d.get("confidence", 0.5))
            except (TypeError, ValueError):
                conf = 0.0
            results.append((theme, conf))
    return results


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/survey_synthetic.csv")
    ap.add_argument("--method", choices=["rules", "llm"], default="rules")
    ap.add_argument("--sample", type=int, default=120, help="size of the hand-coded validation sample")
    ap.add_argument("--review-threshold", type=float, default=0.6)
    args = ap.parse_args()

    df = pd.read_csv(args.data)
    texts = df["open_feedback"].fillna("").tolist()

    if args.method == "llm":
        coded = code_llm(texts)
    else:
        coded = [code_rules(t) for t in texts]
    df["theme"] = [c[0] for c in coded]
    df["theme_confidence"] = [c[1] for c in coded]
    df["needs_human_review"] = df["theme_confidence"] < args.review_threshold

    # ---- validation against the hand-coded sample ----
    sample = df.sample(n=min(args.sample, len(df)), random_state=1)
    labels = sorted(CODEBOOK)
    kappa = cohen_kappa_score(sample["true_theme"], sample["theme"], labels=labels)
    acc = accuracy_score(sample["true_theme"], sample["theme"])
    cm = pd.DataFrame(confusion_matrix(sample["true_theme"], sample["theme"], labels=labels),
                      index=[f"human:{l}" for l in labels], columns=[l[:8] for l in labels])

    interp = ("almost perfect" if kappa > 0.8 else "substantial" if kappa > 0.6 else
              "moderate" if kappa > 0.4 else "weak: do not use without human recoding")
    review_n = int(df["needs_human_review"].sum())

    Path("data").mkdir(exist_ok=True)
    df.drop(columns=["latent_segment"], errors="ignore").to_csv("data/survey_coded.csv", index=False)
    df[df["needs_human_review"]][["respondent_id", "open_feedback", "theme", "theme_confidence"]] \
        .to_csv("data/review_queue.csv", index=False)

    lines = [
        "# Coding validation",
        f"- Method: `{args.method}`",
        f"- Validation sample: {len(sample)} comments",
        f"- Cohen's kappa: **{kappa:.2f}** ({interp}); raw agreement {acc:.0%}",
        f"- Comments flagged for human review (confidence < {args.review_threshold}): {review_n} "
        f"({review_n / len(df):.0%}) -> data/review_queue.csv",
        "",
        "Caveat: demo 'human' labels come from the synthetic generator, so agreement is optimistic.",
        "",
        "## Confusion matrix (rows = human, cols = automated)",
        "```",
        cm.to_string(),
        "```",
    ]
    Path("data/coding_metrics.json").write_text(
        json.dumps({"method": args.method, "kappa": round(float(kappa), 3), "agreement": round(float(acc), 3),
                    "sample": int(len(sample))}), encoding="utf-8")
    Path("reports").mkdir(exist_ok=True)
    Path("reports/coding_validation.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:6]))
    print("Wrote data/survey_coded.csv, data/review_queue.csv, reports/coding_validation.md")


if __name__ == "__main__":
    main()
