# MARBLE reproducibility audit

**How should a benchmark score a team that sends no messages?**

This fork examines how [MultiAgentBench](https://aclanthology.org/2025.acl-long.421/) measures coordination in its Research scenario. The released scorer can give a silent team full coordination credit based on planning alone. A small example shows how that choice can reverse the ranking of two teams.

[Research note](audit/RESEARCH_NOTE.md) · [Audit code](audit/audit.py) · [Reference results](audit/observed-and-synthetic.json) · [Original MARBLE documentation](UPSTREAM.md)

## What changes when silence counts as zero?

The following example uses **synthetic ratings** and the [actual MARBLE scoring function](scripts/run_benchmark.py#L342-L379). Each team has one iteration. Both scoring rules use the same planning ratings and the same messages.

| Team | Planning | Communication | Released scorer | Zero for confirmed silence |
| --- | ---: | ---: | ---: | ---: |
| A | 5/5 | No messages | **100** | 50 |
| B | 4/5 | 3/5 | 70 | **70** |

The scorer drops missing ratings. For Team A, that leaves planning as the only component. Giving silence zero credit instead halves its score. The example shows that a reversal is possible. Whether it occurs in real benchmark runs remains open.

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

## Next experiment

Does the coordination gap between graph and star change when confirmed silence receives zero credit? The [proposed analysis](audit/RESEARCH_NOTE.md#proposed-experiment) holds the transcripts fixed and compares the two scoring rules. The current audit has no live model results.

## Attribution

[Pranav Krishna](https://github.com/bjpranav) maintains this independent audit. The original benchmark, engine and data come from [ulab-uiuc/MARBLE](https://github.com/ulab-uiuc/MARBLE). This fork leaves those files unchanged.

Kunlun Zhu et al. (2025). [MultiAgentBench: Evaluating the Collaboration and Competition of LLM agents](https://aclanthology.org/2025.acl-long.421/). ACL 2025, pp. 8580–8622. [Upstream citation](UPSTREAM.md#citation) · [License](LICENSE)
