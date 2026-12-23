"""Reproduce the Research dataset checks and the synthetic scoring example."""

import argparse
import hashlib
import importlib.util
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Callable, Dict, List

HERE = Path(__file__).resolve().parent
REFERENCE = HERE / 'observed-and-synthetic.json'
REV = 'eae9f15e5b9f1e808f8ff61800b129d5538c1b47'
DATA = 'multiagentbench/research/research_main.jsonl'
RUNNER = 'scripts/run_benchmark.py'
ENGINE = 'marble/engine/engine.py'
# Pin the upstream inputs, allowing new commits that only touch the audit.
SHA256 = {
    DATA: '1c7583f1ee0583ac12a625fb5c19de7b5983344dde89a2254c1782d6309310e9',
    RUNNER: '7888f9eae044ca0e162790657c60cc34ab68141f684d5e8affe68a700cc96e34',
    ENGINE: '063ad5f31f0edab215562817d07785cc0d688549b7c3aa82857c4cf70fe5de78',
}

Record = Dict[str, Any]
Summarize = Callable[[List[Record], str], Record]


def verify_inputs(root: Path) -> None:
    for name, expected in SHA256.items():
        content = (root / name).read_bytes().replace(b'\r\n', b'\n')
        if hashlib.sha256(content).hexdigest() != expected:
            raise ValueError(f'{name} differs from upstream revision {REV}')


def load_summarizer(root: Path) -> Summarize:
    # Load the verified file directly, even when another MARBLE is installed.
    spec = importlib.util.spec_from_file_location('marble_runner', root / RUNNER)
    if spec is None or spec.loader is None:
        raise ImportError(f'Cannot load {root / RUNNER}')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    summarize: Summarize = module.summarize
    return summarize


def inspect_dataset(path: Path) -> Record:
    data = path.read_bytes().replace(b'\r\n', b'\n')
    records = [json.loads(line) for line in data.splitlines() if line.strip()]
    groups: Dict[str, List[Record]] = defaultdict(list)
    for record in records:
        groups[record['task']['content']].append(record)

    repeated = []
    for rows in groups.values():
        if len(rows) > 1:
            configs = {json.dumps(r['agents'], sort_keys=True) for r in rows}
            repeated.append(
                {
                    'ids': [r['task_id'] for r in rows],
                    'sizes': [len(r['agents']) for r in rows],
                    'distinct_agent_configs': len(configs),
                }
            )
    return {
        'sha256': hashlib.sha256(data).hexdigest(),
        'records': len(records),
        'distinct_ids': len({r['task_id'] for r in records}),
        'distinct_prompt_strings': len(groups),
        'one_agent_ids': [r['task_id'] for r in records if len(r['agents']) == 1],
        'repeated_prompts': repeated,
    }


def scoring_example(summarize: Summarize) -> Record:
    def points(planning: int, communication: int) -> float:
        # The runner checks for token_usage to determine completion. This
        # placeholder carries no information about the cost of an actual run.
        row = {
            'task_id': 1,
            'token_usage': 1,
            'planning_scores': [planning],
            'communication_scores': [communication],
        }
        return 20 * float(summarize([row], 'research')['coordination_score'])

    example = {}
    for team, plan, comm in [('A', 5, -1), ('B', 4, 3)]:
        # A is silent by construction. In real data, -1 can also mean a failed
        # judgment. A general replacement of every -1 would misclassify errors.
        example[team] = {
            'planning': plan,
            'stored_communication': comm,
            'runner': points(plan, comm),
            'silence_as_zero': points(plan, 0 if team == 'A' else comm),
        }
    return example


def audit(root: Path) -> Record:
    verify_inputs(root)
    return {
        'marble_commit': REV,
        'dataset_observations': inspect_dataset(root / DATA),
        'synthetic_examples_out_of_100': scoring_example(load_summarizer(root)),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        'checkout',
        type=Path,
        nargs='?',
        default=HERE.parent,
        help='MARBLE checkout to inspect (default: this fork)',
    )
    parser.add_argument(
        '--check',
        action='store_true',
        help='Compare the full output with the committed JSON and exit on a mismatch.',
    )
    args = parser.parse_args()
    try:
        result = audit(args.checkout.resolve())
    except (OSError, ValueError, ImportError) as exc:
        parser.exit(1, f'Audit failed: {exc}\n')
    if args.check:
        if result != json.loads(REFERENCE.read_text(encoding='utf-8')):
            parser.exit(
                1,
                'Output differs from the reference. Rerun without --check to inspect it.\n',
            )
        print('PASS: Research dataset and synthetic scores match the reference.')
    else:
        print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
