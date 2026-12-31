"""Public example evaluator, using a PRACTICE rule only.

Copy this file outside the repository to write a private evaluator.
Usage: python -m examples.example_evaluator request.json result.json
"""
import sys
from pathlib import Path

from core.evaluator import EvaluationRequest, EvaluationResult
from core.timing import weekday

THAW_TASK = 5


def evaluate(request: EvaluationRequest) -> EvaluationResult:
    thaw = [row for row in request.proposal if row.task_id == THAW_TASK]
    if request.start_weekday is None or not thaw:
        return EvaluationResult(request.attempt_id, None)
    if any(weekday(row.start_day, request.start_weekday) == "Friday" for row in thaw):
        return EvaluationResult(request.attempt_id, False, "Cells must not be thawed on a Friday.")
    return EvaluationResult(request.attempt_id, True)


if __name__ == "__main__":
    source, target = map(Path, sys.argv[1:3])
    request = EvaluationRequest.from_json(source.read_text(encoding="utf-8"))
    target.write_text(evaluate(request).to_json(), encoding="utf-8")
