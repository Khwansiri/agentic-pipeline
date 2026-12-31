"""Contract between the public pipeline and an evaluator.

The real evaluator is private and lives outside this repository. It reads one
request as JSON and writes one result as JSON. The request deliberately has no
"condition" field, so the evaluator cannot know whether memory was used.
"""
import json
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Assignment:
    task_id: int
    start_day: int
    finish_day: int


@dataclass(frozen=True)
class EvaluationRequest:
    attempt_id: str
    disruption_id: str
    start_weekday: str | None
    disruption: dict
    proposal: tuple[Assignment, ...]

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2)

    @classmethod
    def from_json(cls, text: str) -> "EvaluationRequest":
        data = json.loads(text)
        data["proposal"] = tuple(Assignment(**row) for row in data["proposal"])
        return cls(**data)


@dataclass(frozen=True)
class EvaluationResult:
    attempt_id: str
    private_valid: bool | None   # None = undetermined, never a pass
    feedback: str | None = None  # one sentence the owner chooses to release, learning cases only

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2)

    @classmethod
    def from_json(cls, text: str) -> "EvaluationResult":
        result = cls(**json.loads(text))
        if result.private_valid is not None and not isinstance(result.private_valid, bool):
            raise ValueError("private_valid must be true, false or null")
        return result
