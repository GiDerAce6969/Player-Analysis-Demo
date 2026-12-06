# Coding validation (preset version)
- Method: `rules`
- Validation sample: 120 comments
- Cohen's kappa: **0.58** (moderate); raw agreement 63%
- Comments flagged for human review (confidence < 0.6): 32 (5%) -> data/review_queue.csv

Caveat: demo 'human' labels come from the synthetic generator, so agreement is optimistic.

## Confusion matrix (rows = human, cols = automated)
```
                             combat_d  monetiza  other_va  pacing  performa  story_ch  tutorial  ui_contr
human:combat_difficulty             7         0         3       0         0         0         0         0
human:monetization                  0         1         9       0         0         1         0         0
human:other_vague                   0         0        10       0         0         0         0         0
human:pacing                        0         0         7      10         0         0         0         0
human:performance_technical         0         0         7       0         8         0         0         0
human:story_characters              0         0         4       0         0         6         0         0
human:tutorial_clarity              0         0         5       0         0         0        17         0
human:ui_controls                   0         0         8       0         0         0         0        17
```



# Coding validation (after implementing LLM)
- Method: `llm`
- Validation sample: 120 comments
- Cohen's kappa: **0.96** (almost perfect); raw agreement 97%
- Comments flagged for human review (confidence < 0.6): 0 (0%) -> data/review_queue.csv

Caveat: demo 'human' labels come from the synthetic generator, so agreement is optimistic.

## Confusion matrix (rows = human, cols = automated)
```
                             combat_d  monetiza  other_va  pacing  performa  story_ch  tutorial  ui_contr
human:combat_difficulty             8         0         0       0         0         0         2         0
human:monetization                  0        11         0       0         0         0         0         0
human:other_vague                   0         0        10       0         0         0         0         0
human:pacing                        0         0         0      17         0         0         0         0
human:performance_technical         0         0         0       2        13         0         0         0
human:story_characters              0         0         0       0         0        10         0         0
human:tutorial_clarity              0         0         0       0         0         0        22         0
human:ui_controls                   0         0         0       0         0         0         0        25
```
