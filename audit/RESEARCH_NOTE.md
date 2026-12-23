# How should a multi-agent benchmark score silence?

**Pranav Krishna** · Reproducibility note · MultiAgentBench, Research scenario

[Project overview](../README.md) · [Code](audit.py) · [Reference results](observed-and-synthetic.json)

A team that sends no messages may have divided its work efficiently, failed to coordinate or had no peer to contact. Each explanation has a different implication for evaluation. This note examines a narrower question. **Can the treatment of absent communication alone change which team ranks first?**

The answer is yes for a constructed pair of teams. Establishing how often it matters requires real execution logs.

## 1. What counts as an opportunity to communicate?

The audit reads every nonempty line in the [Research dataset](../multiagentbench/research/research_main.jsonl) at [upstream revision eae9f15](https://github.com/ulab-uiuc/MARBLE/tree/eae9f15e5b9f1e808f8ff61800b129d5538c1b47). There are 100 records, 100 distinct task IDs and 98 distinct values of `task.content`. The comparison uses exact decoded strings, preserving whitespace and punctuation.

| Task IDs | Number of agents | Observation |
| --- | --- | --- |
| 17 and 32 | 1 each | Neither task provides a peer for direct communication. |
| 8 and 91 | 5 each | The prompt is identical. The agent configurations differ. |
| 41 and 57 | 4 and 5 | The prompt is identical. Even the team size changes. |

The audit compares the full ordered `agents` arrays with object keys sorted. A repeated prompt can represent a distinct experimental condition. Keeping both records and grouping them by prompt during statistical analysis preserves that distinction.

## 2. How the scoring rules differ

[Section 3.3 of the ACL paper](https://aclanthology.org/2025.acl-long.421.pdf#page=6) defines coordination as the average of planning and communication and assigns zero communication credit when no communication occurs. [Appendix Table 5](https://aclanthology.org/2025.acl-long.421.pdf#page=16) uses −1 to label runs with no communication in a human evaluation. A missing-value marker alone does not specify how to aggregate scores.

The maintained implementation makes two decisions.

1. The [engine](../marble/engine/engine.py#L237-L250) records −1 when there are no communications to score. It can also record −1 when the communication judge raises an exception.
2. The [runner](../scripts/run_benchmark.py#L342-L379) drops negative scores, averages the available ratings for each component within a task, then averages the available components. If only planning remains, planning determines the entire coordination score.

The [engine regression test](../tests/test_coordination_audit.py) exercises both paths. Treating every −1 as zero would penalize some teams for a failed evaluation. A defensible alternative requires evidence about why the score is missing.

## 3. A reproducible ranking reversal

Consider two hypothetical multi-agent teams, each with one iteration. Team A is silent by construction. Team B sends messages and receives a communication rating of 3. The audit calls the same upstream `summarize` function twice per team, changing only Team A's communication input from −1 to 0. The displayed scores multiply the raw coordination score by 20.

| Team | Planning | Stored communication | Released scorer | Zero for confirmed silence |
| --- | ---: | ---: | ---: | ---: |
| A | 5 | −1 | 5 × 20 = **100** | (5 + 0) / 2 × 20 = 50 |
| B | 4 | 3 | (4 + 3) / 2 × 20 = 70 | (4 + 3) / 2 × 20 = **70** |

More generally, let `P_A` and `P_B` be the two planning scores, and `C_B` the observed communication score. A strict reversal occurs when `P_A < P_B + C_B < 2 × P_A`. The example satisfies that inequality because `5 < 7 < 10`.

This calculation demonstrates sensitivity to the scoring convention. It cannot establish that the published rankings changed, that the original experiments used this later implementation, or that more communication would improve task quality.

## Reproduce the check

Follow the [installation steps](../README.md#reproduce-the-audit) from the repository root. The audit verifies the SHA-256 digests of the three upstream files after normalizing CRLF line endings to LF. The `marble_commit` field in the JSON identifies the upstream source revision. The fork can contain later documentation and test commits.

```sh
python audit/audit.py --check
python audit/audit.py > rerun.json
diff -u audit/observed-and-synthetic.json rerun.json
```

The JSON separates observations about the dataset from hypothetical scores. The script imports the released summary function without starting the simulation engine. To check a separate MARBLE checkout, pass its root directory as a positional argument.

## Proposed experiment

**Primary question.** How much does the graph-minus-star coordination gap change when confirmed silence receives zero credit? This is a proposed study. No model traces were collected for the present note.

1. **Hold transcripts fixed.** Prefer de-identified, permission-cleared Research logs. If new runs are needed, pilot graph and star on the same 20 distinct multi-agent prompts. Expand to all 98 multi-agent records and the four protocols. Hold models, judge, tools and iteration limits fixed. Record token use, message counts, model failures and tool errors.
2. **Classify the missing scores.** Report the two one-agent records separately. For multi-agent runs, distinguish confirmed silence from failed judgments and missing evidence. Preserve the error log. Report exclusions and coverage for each protocol.
3. **Compare paired scores.** Apply the released rule and the zero-credit rule to the same eligible traces. In the primary analysis, change only wholly silent runs with confirmed opportunities to communicate. Keep partly silent runs unchanged. Analyze zeroing individual silent iterations separately.
4. **Quantify uncertainty.** For every matched task, compute the graph-minus-star gap under each rule and subtract the released gap from the alternative gap. Estimate the mean change and a paired 95% bootstrap interval by resampling prompts. Keep all configurations, protocols and repeats for a prompt together. Report ties, strict reversals, overall rankings and task quality separately.
5. **Check another implementation.** Compare the constructed cases and a permission-cleared sample of traces with [MASEval's MultiAgentBench integration](https://maseval.readthedocs.io/en/stable/benchmark/multiagentbench/). Record the exact software versions and account for differences documented in its [implementation audit](https://github.com/maseval/MASEval/blob/5f110d5b5b802cd24e1be94cf85962f68db84ce8/maseval/benchmark/multiagentbench/PROVENANCE.md).

A separate intervention could disable direct peer messages while controlling for shared memory and information relayed by planners. That experiment would address whether communication improves outcomes. Rescoring fixed traces measures how the evaluation changes.
