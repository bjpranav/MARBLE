# MARBLE benchmark pilot and scoring audit

We compared **GPT-6.3 Astra** and **GPT-6.2 Sol** on the same six [MultiAgentBench](https://aclanthology.org/2025.acl-long.421/) tasks, one per scenario. **Gemini 4 Neon** judged all 12 saved runs. We also audited how MARBLE calculates coordination scores when agents do not communicate.

[Full pilot report](audit/astra-sol/README.md) · [Scores (CSV)](audit/astra-sol/scores.csv) · [Component ratings (CSV)](audit/astra-sol/ratings.csv) · [Original MARBLE documentation](UPSTREAM.md)

## Results judged by Gemini 4 Neon

**Sol scored higher on the Research task, 93.33 to 86.67. The teams tied on task score in the other five scenarios.**

[![MARBLE task and coordination scores for GPT-6.3 Astra and GPT-6.2 Sol, judged by Gemini 4 Neon. The text table below lists all scores.](audit/astra-sol/scores.svg)](audit/astra-sol/README.md)

**TS** measures task performance. **CS** measures coordination. Both use a 0–100 scale. Bold marks the higher score when the teams differed.

<details>
<summary>View scores and round counts by scenario</summary>

| Scenario | Rounds | Astra TS | Astra CS | Sol TS | Sol CS |
| --- | ---: | ---: | ---: | ---: | ---: |
| Research | 1 | 86.67 | 90.00 | **93.33** | **100.00** |
| Minecraft | 2 | 33.33 | **80.00** | 33.33 | 70.00 |
| Database | 2 | 100.00 | 45.00 | 100.00 | **60.00** |
| Coding | 2 | 50.00 | 75.00 | 50.00 | 75.00 |
| Bargaining | 1 | 73.33 | 80.00 | 73.33 | **90.00** |
| Werewolf | 1 cycle | 60.00 | **98.00** | 60.00 | 94.00 |

</details>

Sol led on coordination in Research, Database and Bargaining. Astra led in Minecraft and Werewolf. Both scored 75 for Coding coordination. One task per scenario is too small a sample to rank the models overall.

## How we ran the pilot

- **Graph coordination.** Each model controlled its own agents and planner. We compared one round for Research and Bargaining and two rounds for Minecraft, Database and Coding.
- **Werewolf.** Each team played the villagers for one night and day from the same nine-player opening. Both teams completed three of five objectives.
- **Evaluation.** Neon evaluated 55 saved requests using the recorded agent responses, tool outputs and game logs. The Minecraft block match and Werewolf objectives determined those task scores directly.

The [pilot report](audit/astra-sol/README.md#how-the-pilot-was-scored) documents the scoring criteria and run conditions, including disabled paper lookup in Research and the output limit both teams reached on their first Coding drafts.

## Why Sol scored 100 for Research coordination

On Research task 1, Sol recorded no conversations. The [released MARBLE scorer](scripts/run_benchmark.py#L342-L379) excludes missing ratings, marked `-1`, so Sol’s coordination score came entirely from Neon’s 5/5 planning rating. Astra recorded five conversations and received ratings for both components.

| Team | Conversations | Planning | Communication | Coordination score |
| --- | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 5 | 4/5 | 5/5 | (4 + 5) ÷ 2 × 20 = **90** |
| GPT-6.2 Sol | 0 | 5/5 | No rating | 5 × 20 = **100** |

The same missing marker can also indicate an evaluation failure. We checked the saved conversations to distinguish the two cases.

## Research dataset audit

The audit reads all [100 Research records](multiagentbench/research/research_main.jsonl) in the pinned release.

- **Two tasks have one agent.** Tasks 17 and 32 offer no opportunity for peer communication.
- **There are 98 distinct prompt strings.** Tasks 8 and 91 share a prompt, as do 41 and 57. Both pairs have different agent configurations.

The [research note](audit/RESEARCH_NOTE.md) explains why an absent peer, a silent team and a failed evaluation need separate treatment.

## Reproduce the offline audit

The [audit script](audit/audit.py) checks the Research dataset and synthetic scoring examples using the released scoring function unchanged. It runs with Python 3.11 and PyYAML, requires no API key and does not repeat the live model runs.

```sh
git clone --depth 1 https://github.com/bjpranav/MARBLE.git
cd MARBLE
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install PyYAML==6.0.2
python audit/audit.py --check
```

A successful check prints `PASS: Research dataset and synthetic scores match the reference.` To inspect every result, run the script without `--check`.

```sh
python audit/audit.py
```

The script checks the dataset, engine and scoring script against [upstream commit eae9f15](https://github.com/ulab-uiuc/MARBLE/tree/eae9f15e5b9f1e808f8ff61800b129d5538c1b47). It then compares the observations and example scores with the [committed JSON](audit/observed-and-synthetic.json). The [regression tests](tests/test_coordination_audit.py) also exercise the engine's handling of silence and judge failures. Those tests require the [full MARBLE environment](UPSTREAM.md#installation).

## Next experiment

How often does the coordination score rely on planning alone across graph, star, tree and chain runs? The [proposed analysis](audit/RESEARCH_NOTE.md#proposed-experiment) reports rating coverage alongside the original scores.

## Attribution

[Pranav Krishna](https://github.com/bjpranav) maintains this independent audit. The original benchmark, engine and data come from [ulab-uiuc/MARBLE](https://github.com/ulab-uiuc/MARBLE). This fork leaves those files unchanged.

Kunlun Zhu et al. (2025). [MultiAgentBench: Evaluating the Collaboration and Competition of LLM agents](https://aclanthology.org/2025.acl-long.421/). ACL 2025, pp. 8580–8622. [Upstream citation](UPSTREAM.md#citation) · [License](LICENSE)
