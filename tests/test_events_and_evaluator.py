from pathlib import Path

import pytest

from core.evaluator import Assignment, EvaluationRequest, EvaluationResult
from core.events import parse_disruption
from core.spec import SpecError, load_spec
from examples.example_evaluator import evaluate

SPEC = load_spec(Path(__file__).parents[1] / "usecases/cell-culture/spec.yaml")
OUTAGE = dict(
    disruption_id="d1", type="equipment", target="Incubator", known_day=6, start_day=8,
    duration=2, invalidates_completed=[], interrupts_ongoing=[6],
)


def request(thaw_day=6, start_weekday="Monday"):
    return EvaluationRequest("d1-a1", "d1", start_weekday, OUTAGE, (Assignment(5, thaw_day, thaw_day),))


def test_known_day_is_separate_from_start_day():
    event = parse_disruption(OUTAGE, SPEC)
    assert (event.known_day, event.start_day) == (6, 8)
    assert not event.is_known(5)
    assert event.is_known(6)


def test_follow_up_behavior_blocks_final_cases():
    with pytest.raises(SpecError, match="interruption of ongoing task 6"):
        parse_disruption(OUTAGE, SPEC).require_resolved()
    lost = OUTAGE | {"interrupts_ongoing": [], "invalidates_completed": [5]}
    with pytest.raises(SpecError, match="invalidation of completed task 5"):
        parse_disruption(lost, SPEC).require_resolved()
    parse_disruption(OUTAGE | {"interrupts_ongoing": []}, SPEC).require_resolved()


@pytest.mark.parametrize("change", [
    {"type": "fire"}, {"target": "Robot"}, {"duration": 0}, {"known_day": 0}, {"start_day": 0},
    {"invalidates_completed": [99]}, {"interrupts_ongoing": [99]}, {"interrupts_ongoing": 6},
    {"invalidates_completed": [6]}, {"type": "delay", "target": 99}, {"invalidates": [6]},
])
def test_bad_disruption_is_rejected(change):
    with pytest.raises(SpecError):
        parse_disruption(OUTAGE | change, SPEC)


@pytest.mark.parametrize("field", ["known_day", "invalidates_completed", "interrupts_ongoing"])
def test_missing_field_is_rejected(field):
    with pytest.raises(SpecError, match=field):
        parse_disruption({k: v for k, v in OUTAGE.items() if k != field}, SPEC)


def test_example_evaluator():
    assert evaluate(request(thaw_day=5)).private_valid is False
    assert evaluate(request(thaw_day=6)).private_valid is True
    assert evaluate(request(start_weekday=None)).private_valid is None


def test_json_round_trip_hides_condition():
    original = request()
    assert '"condition"' not in original.to_json()
    restored = EvaluationRequest.from_json(original.to_json())
    assert restored.proposal == original.proposal
    for value in (True, False, None):
        result = EvaluationResult("d1-a1", value)
        assert EvaluationResult.from_json(result.to_json()) == result
    with pytest.raises(ValueError):
        EvaluationResult.from_json('{"attempt_id": "x", "private_valid": "yes"}')
