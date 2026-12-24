# MARBLE API costs for GPT-6.3 Astra and GPT-6.2 Sol

[Project overview](../../README.md) · [Pilot cost data](pilot-costs.csv) · [Offline calculator](calculator.html)

Running both teams on 100 tasks in each of six scenarios would cost an estimated **$1,103.77 for 1,200 runs** at the pilot’s round counts. If every run reached its configured round limit, the same workload would cost **$4,157.88** at the observed cost per round.

The December 2026 pilot measured **12 cases**, one per model and scenario. Both projections rely on those observations. Early stopping can reduce spending, while longer conversations, harder tasks and more retries can push costs above either estimate.

![Projected costs for Astra and Sol across six scenarios at pilot length and at configured round limits. Exact values follow in the table.](costs.svg)

## Projected cost by scenario

Each dollar amount in a scenario row covers **100 runs of one model**. The last row covers 600 runs per model. All amounts are in USD. Totals use unrounded values.

| Scenario | Pilot rounds | Astra · pilot | Sol · pilot | Round limit | Astra · limit | Sol · limit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Research | 1 | $383.07 | $14.48 | 5 | $1,912.71 | $71.35 |
| Minecraft | 2 | $59.14 | $12.54 | 20 | $591.40 | $125.42 |
| Database | 2 | $41.47 | $12.56 | 5 | $103.58 | $31.31 |
| Coding | 2 | $286.64 | $53.22 | 5 | $715.51 | $131.92 |
| Bargaining | 1 | $103.09 | $15.61 | 3 | $307.26 | $45.47 |
| Werewolf | 1 cycle | $95.63 | $26.32 | 1 cycle | $95.63 | $26.32 |
| **Total** | | **$969.04** | **$134.73** | | **$3,726.10** | **$431.78** |

**Research and Coding account for 67% of the combined pilot-length estimate.** Research also shows why extrapolating from a single task is uncertain. On Research task 1, Astra recorded five agent conversations and Sol recorded none. The difference in their costs reflects both token prices and how the teams used the available tools. The [Research audit](../RESEARCH_NOTE.md) describes how MARBLE scores missing communication ratings.

## How to reproduce the estimates

Download [calculator.html](calculator.html) and open it locally to adjust the average number of rounds for each scenario. It works offline and makes no API calls. The [CSV](pilot-costs.csv) gives the 12 inputs and both projections at six decimal places.

For each row, divide the recurring cost by the observed rounds. Multiply by the desired number of rounds and add the one-time final grade. For example, 100 Astra Coding runs at five rounds cost an estimated **$715.51**.

```text
Estimated USD for 100 runs = 100 × (recurring_usd ÷ rounds × target_rounds + final_grade_usd)
Astra Coding at five rounds = 100 × (2.859122 ÷ 2 × 5 + 0.007316) = 715.5121
```

The pilot’s reported input and output token counts were priced at the following Cloudflare catalog rates. GPT-6.1 Terra evaluated both teams and played the wolves in Werewolf.

| Role | Model | Input per million tokens | Output per million tokens |
| --- | --- | ---: | ---: |
| Agents and planner | GPT-6.3 Astra | $8 | $40 |
| Agents and planner | GPT-6.2 Sol | $2 | $10 |
| Evaluator and wolves | GPT-6.1 Terra | $1 | $5 |

The matched cases cost **$11.04** at these rates. The two teams’ total recorded usage was **$12.52**, including additional rounds and grading outside the comparison. The projection counts only the matched rounds, their metered retries and their evaluations. Cached input is priced at the full input rate. Setup probes, requests without usage data, gateway fees and local infrastructure are excluded.

## Pilot conditions

The pilot used [this fork at revision 056add0](https://github.com/bjpranav/MARBLE/tree/056add0819aa65820efe421f6a4a616d10521f05). The [graph engine](../../marble/engine/engine.py) ran the first available task in each of five scenarios. Werewolf used its separate game loop.

- **Research and Bargaining** use the first complete round and its final grade. Research allowed agent messaging with external paper lookup disabled.
- **Minecraft, Database and Coding** use two rounds each. The Minecraft run included coordination grading. Both initial Coding drafts reached the output limit.
- **Werewolf** uses one night and day from the same newly generated nine-player opening. The projection assumes 100 such cycles per model.

A larger sample would help measure how costs vary across tasks, especially for Research and long Minecraft runs.
