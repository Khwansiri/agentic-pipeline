"""Day-counting rules. Every other module must use these functions."""
from core.spec import WEEKDAYS, Spec, topological_order


def finish_day(start: int, duration: int) -> int:
    """Finish day is included: a 3-day task starting on day 7 finishes on day 9."""
    return start + duration - 1


def waiting_days(finish: int, next_start: int) -> int:
    """Full calendar days strictly between a finish day and the next start day.

    Weekends count. Finish day 9 and start day 10 gives 0; start day 12 gives 2.
    A negative result means the next task starts too early.
    """
    return next_start - finish - 1


def wait_within_limit(finish: int, next_start: int, limit: int | None) -> bool | None:
    """Return None when the limit is unresolved, so it can never count as a pass."""
    wait = waiting_days(finish, next_start)
    if wait < 0:
        return False
    return None if limit is None else wait <= limit


def weekday(day: int, start_weekday: str) -> str:
    return WEEKDAYS[(WEEKDAYS.index(start_weekday) + day - 1) % 7]


def earliest_schedule(spec: Spec) -> dict[int, tuple[int, int]]:
    """Earliest {task: (start, finish)} from task links alone.

    It ignores resource limits, so it is a baseline, not a solver.
    """
    result: dict[int, tuple[int, int]] = {}
    for task_id in topological_order(spec):
        task = spec.tasks[task_id]
        start = 1 + max((result[p][1] for p in task.predecessors), default=0)
        result[task_id] = (start, finish_day(start, task.duration))
    return result
