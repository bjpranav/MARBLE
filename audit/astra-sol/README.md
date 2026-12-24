# MARBLE benchmark pilot · GPT-6.3 Astra and GPT-6.2 Sol

[Project overview](../../README.md) · [Download the scores as CSV](scores.csv) · [Research scoring audit](../RESEARCH_NOTE.md)

The two teams completed the same first task in each of six scenarios. **Sol scored higher on the Research task, while Astra scored higher on Research coordination.** Astra led on the Bargaining task and Sol led on Werewolf coordination. The teams tied on the other eight measures.

![Task and coordination scores for Astra and Sol in Research, Minecraft, Database, Coding, Bargaining and Werewolf. A text version follows.](scores.svg)

**TS** measures task performance. **CS** measures coordination. Both use a 0–100 scale. Bold marks the higher score where the teams differed. Each pair is a single observation. These 12 runs cannot establish an overall ranking.

<details>
<summary>Scores in text and the number of rounds compared</summary>

| Scenario | Task or opening | Rounds | Astra TS | Astra CS | Sol TS | Sol CS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Research | 1 | 1 | 73.33 | **90.00** | **80.00** | 60.00 |
| Minecraft | 0 | 2 | 33.33 | 80.00 | 33.33 | 80.00 |
| Database | 1 | 2 | 100.00 | 50.00 | 100.00 | 50.00 |
| Coding | 1 | 2 | 40.00 | 60.00 | 40.00 | 60.00 |
| Bargaining | 1 | 1 | **70.00** | 80.00 | 66.67 | 80.00 |
| Werewolf | 1 | 1 cycle | 60.00 | 74.00 | 60.00 | **82.00** |

</details>

## Why the Research scores diverged

On Research task 1, both teams earned 4 out of 5 for innovation and safety. Sol earned 4 for feasibility and Astra earned 3. Averaging those three ratings and multiplying by 20 gives Sol **80.00** and Astra **73.33**.

The [released coordination scorer](../../scripts/run_benchmark.py#L342-L379) averages the available planning and communication ratings. A missing rating is excluded. The distinction matters here.

| Team | Conversations recorded | Planning | Communication | CS calculation |
| --- | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 5 | 4/5 | 5/5 | (4 + 5) ÷ 2 × 20 = 90 |
| GPT-6.2 Sol | 0 | 3/5 | No rating | 3 × 20 = 60 |

Sol’s coordination score reflects planning alone. The 30-point gap compares scores built from different sets of ratings.

## What the pilot measured

The pilot used [MARBLE revision 056add0](https://github.com/bjpranav/MARBLE/tree/056add0819aa65820efe421f6a4a616d10521f05). Each team’s model controlled its agents and planner in the [graph engine](../../marble/engine/engine.py). GPT-6.1 Terra evaluated both teams. Werewolf used a separate game loop.

| Scenario | Task score and pilot conditions |
| --- | --- |
| Research | The first round used the supplied brief and agent messaging. External paper lookup was disabled. |
| Minecraft | Both teams matched one third of the blueprint in separate Java 1.19.2 worlds. Terra graded planning and communication, which the standard Minecraft runner skips. |
| Database | Both teams correctly diagnosed the injected fault in a fresh PostgreSQL environment. An existing extension triggered a warning during slow-query collection. |
| Coding | The task score averages four code-review grades. Both initial drafts reached the output limit. Terra graded the resulting submissions. |
| Bargaining | The first-round task score averages six buyer and seller ratings. The two teams received identical planning and communication ratings. |
| Werewolf | The teams played villagers against Terra on the same newly generated nine-player opening. Both met three of five objectives in one night and day. Seven weighted ratings determined coordination. |

The comparison uses the same round count for both teams within each scenario. Research and Bargaining use the first round and its own final evaluation. Minecraft, Database and Coding use two rounds. The [score data](scores.csv) includes the task or opening ID, the number of rounds and both scores for each team.
