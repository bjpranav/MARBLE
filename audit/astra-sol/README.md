# MARBLE benchmark pilot · Astra and Sol

[Project overview](../../README.md) · [Neon scores](scores.csv) · [Terra scores](terra-scores.csv) · [Component ratings](ratings.csv)

## Gemini 4 Neon · Primary judge

**Sol led on the Research task. The teams tied on task score in the other five scenarios.** Neon gave Sol higher coordination scores in Research, Database and Bargaining. Astra led on coordination in Minecraft and Werewolf. Both scored 75 on Coding coordination.

![Gemini 4 Neon scores for GPT-6.3 Astra and GPT-6.2 Sol across six scenarios. The table below gives the same scores in text.](scores.svg)

**TS** measures task performance. **CS** measures coordination. Both run from 0 to 100. Bold marks the higher score when the teams differed. Each cell comes from one task, so the pilot cannot establish a general ranking.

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

## GPT-6.1 Terra · Original judge

Terra evaluated the same 12 cases during the original pilot. The [original score data](terra-scores.csv) are unchanged.

![Original GPT-6.1 Terra scores for both teams on the same six scenarios. The table below gives the scores in text.](terra-scores.svg)

<details>
<summary>Terra scores in text, with task IDs and round counts</summary>

| Scenario | Task or opening | Rounds | Astra TS | Astra CS | Sol TS | Sol CS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Research | 1 | 1 | 73.33 | **90.00** | **80.00** | 60.00 |
| Minecraft | 0 | 2 | 33.33 | 80.00 | 33.33 | 80.00 |
| Database | 1 | 2 | 100.00 | 50.00 | 100.00 | 50.00 |
| Coding | 1 | 2 | 40.00 | 60.00 | 40.00 | 60.00 |
| Bargaining | 1 | 1 | **70.00** | 80.00 | 66.67 | 80.00 |
| Werewolf | 1 | 1 cycle | 60.00 | 74.00 | 60.00 | **82.00** |

</details>

## What changed with the judge?

Neon assigned a higher score in 13 of the 24 comparisons, a lower score in two and the same score in nine. The agent responses, tool outputs and game outcomes were fixed. The differences reflect how the judges rated the same evidence.

| Measure | Terra | Neon |
| --- | --- | --- |
| Research coordination | Astra led 90 to 60 | Sol led 100 to 90 |
| Werewolf coordination | Sol led 82 to 74 | Astra led 98 to 94 |
| Bargaining task | Astra led 70.00 to 66.67 | Both scored 73.33 |
| Coding task | Both scored 40 | Both scored 50 |

### Why Sol received 100 for Research coordination

The [released scorer](../../scripts/run_benchmark.py#L342-L379) excludes missing communication ratings. Sol recorded no conversations on Research task 1, so its score depends entirely on the planning rating. **A coordination score of 100 in this case tells us only that Neon rated Sol’s plan 5 out of 5.** Terra rated that plan 3 out of 5.

| Team | Recorded conversations | Neon planning | Neon communication | Neon CS | Terra planning | Terra communication | Terra CS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 5 | 4/5 | 5/5 | 90 | 4/5 | 5/5 | 90 |
| GPT-6.2 Sol | 0 | 5/5 | No rating | 100 | 3/5 | No rating | 60 |

The [Research scoring audit](../RESEARCH_NOTE.md) explains why missing communication ratings matter when comparing teams.

## How the comparison was run

The pilot used [MARBLE revision 056add0](https://github.com/bjpranav/MARBLE/tree/056add0819aa65820efe421f6a4a616d10521f05). Each team’s model controlled its agents and planner in the five [graph scenarios](../../marble/engine/engine.py). Werewolf used a separate game loop.

Neon evaluated 55 saved judge requests, including planning, communication, milestones and task-specific evaluation. Each accepted request used the original messages and tool definitions. Two initial Coding evaluations contained an extra instruction. They were discarded and repeated with the original prompts. No agent actions were regenerated. Each judge supplied one set of ratings per case.

| Scenario | Evidence and scoring |
| --- | --- |
| Research | The first round used the supplied brief and agent messaging. External paper lookup was disabled. Task score averages innovation, safety and feasibility. |
| Minecraft | Each team matched one third of the blueprint in two rounds. The block match sets TS. Both judges evaluated coordination, which the standard Minecraft runner skips. |
| Database | After two rounds, each judge extracted the predicted labels from the saved diagnoses. Both teams identified the injected fault. An existing extension triggered a warning during slow-query collection. |
| Coding | Both initial drafts reached the output limit. Each judge graded the code available after two rounds on four criteria. Both gave each submission 1/5 for executability. |
| Bargaining | Each judge rated the buyer and seller separately after the first round. TS averages the six ratings. |
| Werewolf | Both villager teams faced Terra as the wolves for one night and day from the same generated opening. Both met three of five objectives. Only the seven weighted coordination ratings were reassessed. |

The [component ratings](ratings.csv) use −1 for an absent communication rating. For graph coordination, take the mean of the valid ratings for each component, average the available component means, and multiply by 20. Milestone counts do not affect TS or CS. For Werewolf, the [game evaluator](../../marble/evaluator/werewolf_evaluator.py#L332-L358) applies its own weights.
