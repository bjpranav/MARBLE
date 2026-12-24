# MARBLE reproducibility audit

**What goes into a MARBLE coordination score?**

This fork checks the Research dataset and reproduces how the [MultiAgentBench](https://aclanthology.org/2025.acl-long.421/) runner combines planning and communication ratings. It uses the released scoring function unchanged.

[Research note](audit/RESEARCH_NOTE.md) · [Audit code](audit/audit.py) · [Reference results](audit/observed-and-synthetic.json) · [Original MARBLE documentation](UPSTREAM.md)

## How the released scorer handles missing ratings

The [MARBLE runner](scripts/run_benchmark.py#L342-L379) excludes missing ratings, marked `-1`. When a task has a planning rating and no communication rating, its coordination score comes from planning alone.

| Synthetic example | Planning | Communication | Coordination out of 100 |
| --- | ---: | --- | ---: |
| A | 5/5 | No rating (`-1`) | 100 |
| B | 4/5 | 3/5 | 70 |

These examples illustrate the calculation. The same missing marker can represent an empty transcript or an evaluation failure. Determining which occurred requires execution logs.

## What the dataset contains

The audit reads all [100 Research records](multiagentbench/research/research_main.jsonl) in the pinned release.

- **Two tasks have one agent.** Tasks 17 and 32 offer no opportunity for peer communication.
- **There are 98 distinct prompt strings.** Tasks 8 and 91 share a prompt, as do 41 and 57. Both pairs have different agent configurations.

The [research note](audit/RESEARCH_NOTE.md) explains why an absent peer, a silent team and a failed evaluation need separate treatment.

## Reproduce the audit

Use Python 3.11 and PyYAML. The audit runs locally without an API key, a model or the full MARBLE environment.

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

## MARBLE benchmark pilot

**Gemini 4 Neon** evaluated 12 saved runs by GPT-6.3 Astra and GPT-6.2 Sol across six scenarios. The [pilot report](audit/astra-sol/README.md) shows task and coordination scores and explains why Sol received 100 for Research coordination despite recording no conversations.

[![Gemini 4 Neon task and coordination scores for Astra and Sol across six scenarios](audit/astra-sol/scores.svg)](audit/astra-sol/README.md)

## Next experiment

How often does the coordination score rely on planning alone across graph, star, tree and chain runs? The [proposed analysis](audit/RESEARCH_NOTE.md#proposed-experiment) reports rating coverage alongside the original scores. The scoring audit uses synthetic examples. The pilot covers graph runs and one Werewolf opening.

## Attribution

[Pranav Krishna](https://github.com/bjpranav) maintains this independent audit. The original benchmark, engine and data come from [ulab-uiuc/MARBLE](https://github.com/ulab-uiuc/MARBLE). This fork leaves those files unchanged.

Kunlun Zhu et al. (2025). [MultiAgentBench: Evaluating the Collaboration and Competition of LLM agents](https://aclanthology.org/2025.acl-long.421/). ACL 2025, pp. 8580–8622. [Upstream citation](UPSTREAM.md#citation) · [License](LICENSE)
