# What goes into a MARBLE coordination score?

**Pranav Krishna** · Reproducibility note · MultiAgentBench, Research scenario

[Project overview](../README.md) · [Code](audit.py) · [Reference results](observed-and-synthetic.json)

A coordination score can reflect both planning and communication, or planning alone. This note checks when each case arises in the released MARBLE runner and whether the Research tasks give agents an opportunity to communicate. The audit preserves all input ratings and uses the upstream scoring function unchanged.

## 1. What counts as an opportunity to communicate?

The audit reads every nonempty line in the [Research dataset](../multiagentbench/research/research_main.jsonl) at [upstream revision eae9f15](https://github.com/ulab-uiuc/MARBLE/tree/eae9f15e5b9f1e808f8ff61800b129d5538c1b47). There are 100 records, 100 distinct task IDs and 98 distinct values of `task.content`. The comparison uses exact decoded strings, preserving whitespace and punctuation.

| Task IDs | Number of agents | Observation |
| --- | --- | --- |
| 17 and 32 | 1 each | Neither task provides a peer for direct communication. |
| 8 and 91 | 5 each | The prompt is identical. The agent configurations differ. |
| 41 and 57 | 4 and 5 | The prompt is identical. Even the team size changes. |

The audit compares the full ordered `agents` arrays with object keys sorted. A repeated prompt can represent a distinct experimental condition. Keeping both records and grouping them by prompt during statistical analysis preserves that distinction.

## 2. How MARBLE aggregates ratings

[Section 3.3 of the ACL paper](https://aclanthology.org/2025.acl-long.421.pdf#page=6) describes planning and communication as the two components of coordination. [Appendix Table 5](https://aclanthology.org/2025.acl-long.421.pdf#page=16) uses −1 to label runs with no communication in a human evaluation.

The maintained implementation makes two decisions.

1. The [engine](../marble/engine/engine.py#L237-L250) records −1 when there are no communications to score. It can also record −1 when the communication judge raises an exception.
2. The [runner](../scripts/run_benchmark.py#L342-L379) drops negative scores, averages the available ratings for each component within a task, then averages the available components. If only planning remains, planning determines the entire coordination score.

The [engine regression test](../tests/test_coordination_audit.py) exercises both paths. The marker alone cannot distinguish an empty transcript from a failed judgment.

## 3. Reproducing the released calculation

Each example below represents one hypothetical team and one iteration. The audit passes the recorded values directly to the upstream `summarize` function. It multiplies the raw coordination score by 20 for display on a 100-point scale.

| Example | Planning | Stored communication | Calculation | Coordination |
| --- | ---: | ---: | --- | ---: |
| A | 5 | −1 | 5 × 20 | 100 |
| B | 4 | 3 | (4 + 3) / 2 × 20 | 70 |

Example A has no communication rating. Its score reflects only the planning rating. Example B has both ratings. These constructed cases verify the calculation. Real execution logs are needed to measure how frequently each case occurs.

## Reproduce the check

Follow the [installation steps](../README.md#reproduce-the-audit) from the repository root. The audit verifies the SHA-256 digests of the three upstream files after normalizing CRLF line endings to LF. The `marble_commit` field in the JSON identifies the upstream source revision. The fork can contain later documentation and test commits.

```sh
python audit/audit.py --check
python audit/audit.py > rerun.json
diff -u audit/observed-and-synthetic.json rerun.json
```

The JSON separates observations about the dataset from hypothetical scores. The script imports the released summary function without starting the simulation engine. To check a separate MARBLE checkout, pass its root directory as a positional argument.

## Proposed experiment

**How often does the coordination score rely on planning alone?** No model traces were collected for this note.

1. **Use matched tasks.** Compare graph, star, tree and chain on the same Research records with the same models, judge, tools and iteration limits. Report the two single-agent records separately.
2. **Check the logs.** For each task, count valid planning and communication ratings. Use transcripts and error logs to distinguish absent messages from failed judgments. Label ambiguous cases as unknown.
3. **Report coverage alongside the original scores.** For each protocol, report the share of completed tasks scored on both components, planning alone, communication alone or neither. Include the number of failed runs. Keep the released scoring rule throughout.
4. **Estimate uncertainty.** For comparisons between protocols, resample prompts together with their configurations and repeats. Report paired 95% bootstrap intervals for differences in the share of tasks scored on planning alone.

Coverage describes which ratings contribute to the score. Evaluating whether communication improves task outcomes would require a separate experiment.
