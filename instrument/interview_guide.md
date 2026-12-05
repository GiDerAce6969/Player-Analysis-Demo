# Moderated Session Guide: First-Hour Walkthrough

**Length:** 45 minutes · **Format:** remote or in-person, screen + audio recorded with consent
**Goal:** understand *where* new players stall in the first hour and *why* (RQ3).

## Moderator principles
- Ask open questions, then stay quiet. Silence gets more than a follow-up question.
- Never explain the game or defend a design choice. If the player is stuck, note it, wait, then ask what they expected to happen.
- Don't ask "would you…" (hypotheticals). Ask about what they just did or what happened last time.
- Don't lead: "How did that feel?" not "Was that confusing?"

## 1. Welcome and consent (5 min)
Explain purpose ("we're testing the game, not you"), recording, right to stop, and that there are no wrong answers.
Confirm consent on the recording.

## 2. Warm-up (5 min)
- "Tell me about the last game you played for more than a few hours. What kept you coming back?"
- "How did you first hear about [GAME]?"

*Listen for: motivation profile (maps to survey section A), genre experience, expectations going in.*

## 3. Think-aloud play (20 min)
Task: "Start from where you left off (or the beginning if new) and play like you normally would. Say out loud what
you're thinking, what you're looking for, and anything that surprises you."

**Observe and log** (use the table below):
- Time to first fight, first menu visit, first confusion
- Skipped text or cutscenes
- Wrong taps / misread UI
- Moments of delight (also data!)

**Neutral probes** (use sparingly, after the moment passes):
- "What were you trying to do just then?"
- "What did you expect to happen when you tapped that?"
- "Tell me more about that."

## 4. Reflection (10 min)
- "Walk me back through the session. What stands out?"
- "Was there a point where you thought about stopping? What was going on?"
- "If you could change one thing about the first hour, what would it be and why?"
- "How would you describe this game to a friend?"

## 5. Wrap-up (5 min)
Thank them, explain incentive timing, ask if anything they said should be excluded from the report.

## Observation log template
| Time | Where in game | What happened (observed) | Player said | Severity (0-3) | Theme code |
|---|---|---|---|---|---|
| 00:04 | Tutorial 1 | Tapped skip on dialogue, then asked what the quest was | "wait, what am I doing?" | 2 | tutorial_clarity |

*Theme codes reuse the survey codebook in `src/code_feedback.py` so quant and qual findings line up.*

## Synthesis steps
1. Within 24 hours: finish notes, tag moments with theme codes, mark top 3 surprises per session.
2. Build a friction map: x-axis = first-hour timeline, y-axis = number of players who hit each issue.
3. Pull 60-90 second clips for the 3-5 most severe, most frequent issues.
4. Triangulate with survey themes: issues that show up in both are the priority list.
