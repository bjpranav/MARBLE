"""Regression tests for the offline Research reproducibility audit."""

import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from audit.audit import DATA, REFERENCE, audit, verify_inputs
from marble.engine.engine import Engine


def test_audit_matches_reference() -> None:
    result = audit(Path(__file__).resolve().parents[1])
    assert result == json.loads(REFERENCE.read_text(encoding='utf-8'))
    example = result['synthetic_examples_out_of_100']
    assert example['A']['stored_communication'] == -1
    assert example['A']['runner'] == 100.0
    assert example['B']['runner'] == 70.0


def test_changed_input_is_rejected(tmp_path: Path) -> None:
    dataset = tmp_path / DATA
    dataset.parent.mkdir(parents=True)
    dataset.write_text('{}\n', encoding='utf-8')
    with pytest.raises(ValueError, match='research_main.jsonl'):
        verify_inputs(tmp_path)


def test_silence_and_failed_judgment_share_a_marker() -> None:
    # Exercise the real engine method without a provider or a simulation.
    engine = Engine.__new__(Engine)
    judge = Mock(side_effect=ValueError('simulated judge failure'))
    scores: list[int] = []
    engine.evaluator = SimpleNamespace(  # type: ignore[assignment]
        evaluate_communication=judge, metrics={'communication_score': scores}
    )
    engine.environment = Mock()
    engine.logger = Mock()
    engine.task = 'Discuss a proposal.'
    engine._score_communication([])
    judge.assert_not_called()
    assert scores == [-1]
    engine._score_communication(['Agent A sent a message.'])
    judge.assert_called_once()
    assert scores == [-1, -1]
