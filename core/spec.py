"""Load and validate a scheduling problem. Knows nothing about any use case."""
from dataclasses import dataclass
from pathlib import Path

import yaml

WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


class SpecError(ValueError):
    """The problem description is wrong or incomplete."""


@dataclass(frozen=True)
class Task:
    id: int
    name: str
    duration: int
    predecessors: tuple[int, ...]
    resource: str
    has_max_wait: bool = False
    max_wait_after: int | None = None


@dataclass(frozen=True)
class Spec:
    name: str
    start_weekday: str | None
    resources: dict[str, int]
    tasks: dict[int, Task]

    @property
    def unresolved(self) -> list[str]:
        """Values the owner has not decided yet."""
        missing = [] if self.start_weekday else ["start_weekday"]
        missing += [
            f"task {t.id}: max_wait_after"
            for t in self.tasks.values()
            if t.has_max_wait and t.max_wait_after is None
        ]
        return missing

    def require_resolved(self) -> None:
        """Call before generating final cases."""
        if self.unresolved:
            raise SpecError("unresolved values: " + "; ".join(self.unresolved))


def is_int(value, minimum: int) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= minimum


def load_spec(path: str | Path) -> Spec:
    return parse_spec(yaml.safe_load(Path(path).read_text(encoding="utf-8")))


def parse_spec(data: dict) -> Spec:
    try:
        weekday = data["start_weekday"]
        resources = dict(data["resources"])
        tasks: dict[int, Task] = {}
        for row in data["tasks"]:
            if row["id"] in tasks:
                raise SpecError(f"duplicate task id {row['id']}")
            tasks[row["id"]] = Task(
                id=row["id"],
                name=row["name"],
                duration=row["duration"],
                predecessors=tuple(row["predecessors"]),
                resource=row["resource"],
                has_max_wait="max_wait_after" in row,
                max_wait_after=row.get("max_wait_after"),
            )
        spec = Spec(data["name"], weekday, resources, tasks)
    except (KeyError, TypeError) as error:
        raise SpecError(f"missing or malformed field: {error}") from error
    _validate(spec)
    return spec


def _validate(spec: Spec) -> None:
    if spec.start_weekday is not None and spec.start_weekday not in WEEKDAYS:
        raise SpecError(f"unknown start_weekday {spec.start_weekday!r}")
    for name, capacity in spec.resources.items():
        if not is_int(capacity, 1):
            raise SpecError(f"resource {name}: capacity must be an integer >= 1")
    for task in spec.tasks.values():
        if not is_int(task.duration, 1):
            raise SpecError(f"task {task.id}: duration must be an integer >= 1")
        if task.resource not in spec.resources:
            raise SpecError(f"task {task.id}: unknown resource {task.resource!r}")
        if task.max_wait_after is not None and not is_int(task.max_wait_after, 0):
            raise SpecError(f"task {task.id}: max_wait_after must be an integer >= 0")
        for previous in task.predecessors:
            if previous not in spec.tasks:
                raise SpecError(f"task {task.id}: unknown predecessor {previous}")
    topological_order(spec)


def topological_order(spec: Spec) -> list[int]:
    done: list[int] = []
    waiting = dict(spec.tasks)
    while waiting:
        ready = [i for i, t in waiting.items() if all(p in done for p in t.predecessors)]
        if not ready:
            raise SpecError(f"cycle among tasks {sorted(waiting)}")
        for task_id in ready:
            done.append(task_id)
            del waiting[task_id]
    return done
