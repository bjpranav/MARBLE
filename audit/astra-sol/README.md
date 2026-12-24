# MARBLE benchmark pilot · Astra and Sol

[Project overview](../../README.md) · [Scores](scores.csv) · [Component ratings](ratings.csv)

## Results from Gemini 4 Neon

**Sol led on the Research task. The teams tied on task score in the other five scenarios.** Neon gave Sol higher coordination scores in Research, Database and Bargaining. Astra led on coordination in Minecraft and Werewolf. Both scored 75 on Coding coordination.

![Gemini 4 Neon scores for GPT-6.3 Astra and GPT-6.2 Sol across six scenarios. The table below gives the same scores in text.](scores.svg)

**TS** measures task performance. **CS** measures coordination. Both run from 0 to 100. Bold marks the higher score when the teams differed. Each team completed one task per scenario, so this pilot cannot establish a general ranking.

<details>
<summary>Neon scores in text, with task IDs and round counts</summary>

| Scenario | Task or opening | Rounds | Astra TS | Astra CS | Sol TS | Sol CS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Research | 1 | 1 | 86.67 | 90.00 | **93.33** | **100.00** |
| Minecraft | 0 | 2 | 33.33 | **80.00** | 33.33 | 70.00 |
| Database | 1 | 2 | 100.00 | 45.00 | 100.00 | **60.00** |
| Coding | 1 | 2 | 50.00 | 75.00 | 50.00 | 75.00 |
| Bargaining | 1 | 1 | 73.33 | 80.00 | 73.33 | **90.00** |
| Werewolf | 1 | 1 cycle | 60.00 | **98.00** | 60.00 | 94.00 |

</details>

## Why Sol received 100 for Research coordination

The [released scorer](../../scripts/run_benchmark.py#L342-L379) excludes missing communication ratings. Sol recorded no conversations on Research task 1, so its coordination score reflects planning alone. Neon rated Sol’s plan 5 out of 5.

| Team | Recorded conversations | Planning | Communication | Coordination score |
| --- | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 5 | 4/5 | 5/5 | (4 + 5) ÷ 2 × 20 = 90 |
| GPT-6.2 Sol | 0 | 5/5 | No rating | 5 × 20 = 100 |

The [Research scoring audit](../RESEARCH_NOTE.md) explains why missing communication ratings matter when comparing teams.

## How the pilot was scored

The pilot used [MARBLE revision 056add0](https://github.com/bjpranav/MARBLE/tree/056add0819aa65820efe421f6a4a616d10521f05). Each team’s model controlled its agents and planner in the five [graph scenarios](../../marble/engine/engine.py). Werewolf used a separate game loop.

Gemini 4 Neon evaluated 55 saved requests covering planning, communication, milestones and task performance. The agent responses, tool outputs and game outcomes stayed fixed. Two initial Coding evaluations contained an extra instruction. The pilot excluded those responses and repeated the evaluations using the original prompts.

| Scenario | Evidence and scoring |
| --- | --- |
| Research | The first round used the supplied brief and agent messaging. External paper lookup was disabled. TS averages innovation, safety and feasibility ratings and scales the result to 100. |
| Minecraft | Each team matched one third of the blueprint in two rounds. The block match sets TS. Neon graded coordination, which the standard Minecraft runner skips. |
| Database | After two rounds, Neon extracted the predicted labels from the saved diagnoses. Both teams identified the injected fault. An existing extension triggered a warning during slow-query collection. |
| Coding | Both initial drafts reached the output limit. Neon graded the code available after two rounds on four criteria. Both submissions received 1/5 for executability. |
| Bargaining | Neon rated the buyer and seller separately after the first round. TS uses the mean of the six ratings, scaled to 100. |
| Werewolf | Both teams played the villagers from the same nine-player opening for one night and day. Both met three of five objectives. Neon rated seven aspects of coordination using the saved game logs. |

The [component ratings](ratings.csv) use −1 for an absent communication rating. For graph coordination, take the mean of the valid ratings for each component, average the available component means, and multiply by 20. Milestone counts do not affect TS or CS. For Werewolf, the [game evaluator](../../marble/evaluator/werewolf_evaluator.py#L332-L358) applies its own weights.
