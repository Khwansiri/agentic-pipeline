import copy
from pathlib import Path

import pytest
import yaml

from core.spec import SpecError, load_spec, parse_spec
from core.timing import earliest_schedule, waiting_days, weekday

PATH = Path(__file__).parents[1] / "usecases/cell-culture/spec.yaml"


@pytest.fixture
def data():
    return copy.deepcopy(yaml.safe_load(PATH.read_text(encoding="utf-8")))


def test_baseline_takes_19_days_within_capacity():
    spec = load_spec(PATH)
    plan = earliest_schedule(spec)
    assert max(finish for _, finish in plan.values()) == 19
    for day in range(1, 20):
        for resource, capacity in spec.resources.items():
            busy = [i for i, (s, f) in plan.items() if s <= day <= f and spec.tasks[i].resource == resource]
            assert len(busy) <= capacity


@pytest.mark.parametrize("field,value,message", [
    ("predecessors", [99], "unknown predecessor"),
    ("predecessors", [12], "cycle"),
    ("resource", "Robot", "unknown resource"),
    ("duration", 0, "duration"),
    ("duration", 1.5, "duration"),
    ("max_wait_after", -1, "max_wait_after"),
])
def test_bad_task_is_rejected(data, field, value, message):
    data["tasks"][0][field] = value
    with pytest.raises(SpecError, match=message):
        parse_spec(data)


def test_duplicate_id_and_missing_field_are_rejected(data):
    broken = copy.deepcopy(data)
    broken["tasks"][1]["id"] = 1
    with pytest.raises(SpecError, match="duplicate"):
        parse_spec(broken)
    del data["tasks"][0]["resource"]
    with pytest.raises(SpecError, match="missing"):
        parse_spec(data)


def test_unresolved_values_block_final_cases(data):
    data["start_weekday"] = None
    data["tasks"][5]["max_wait_after"] = None
    with pytest.raises(SpecError, match="start_weekday.*task 6"):
        parse_spec(data).require_resolved()
    data["start_weekday"] = "Monday"
    for task in data["tasks"]:
        if "max_wait_after" in task:
            task["max_wait_after"] = 0
    parse_spec(data).require_resolved()


@pytest.mark.parametrize("next_start,expected", [(9, -1), (10, 0), (11, 1), (12, 2)])
def test_waiting_days(next_start, expected):
    assert waiting_days(9, next_start) == expected


def test_weekday():
    assert weekday(1, "Monday") == "Monday"
    assert weekday(6, "Monday") == "Saturday"
    assert weekday(8, "Monday") == "Monday"
