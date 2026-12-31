"""Disruptions. Consequences are always stated, never inferred."""
from dataclasses import dataclass

from core.spec import Spec, SpecError, is_int

FIELDS = (
    "disruption_id", "type", "target", "known_day", "start_day", "duration",
    "invalidates_completed", "interrupts_ongoing",
)


@dataclass(frozen=True)
class Disruption:
    disruption_id: str
    type: str                               # delay | absence | equipment
    target: int | str                       # task id for delay, resource name otherwise
    known_day: int                          # day the agent learns about the event
    start_day: int                          # day its effect begins
    duration: int                           # delay: extra days; otherwise days unavailable
    invalidates_completed: tuple[int, ...]  # finished tasks whose result is lost
    interrupts_ongoing: tuple[int, ...]     # tasks stopped while in progress

    def is_known(self, day: int) -> bool:
        return self.known_day <= day

    @property
    def unresolved(self) -> list[str]:
        """Listed tasks whose follow-up behavior the owner has not defined yet."""
        return [
            f"{self.disruption_id}: what follows invalidation of completed task {i}"
            for i in self.invalidates_completed
        ] + [
            f"{self.disruption_id}: what follows interruption of ongoing task {i}"
            for i in self.interrupts_ongoing
        ]

    def require_resolved(self) -> None:
        """Call before generating final cases."""
        if self.unresolved:
            raise SpecError("unresolved behavior: " + "; ".join(self.unresolved))


def parse_disruption(data: dict, spec: Spec) -> Disruption:
    missing = [key for key in FIELDS if key not in data]
    unknown = [key for key in data if key not in FIELDS]
    if missing or unknown:
        raise SpecError(f"disruption fields missing: {missing}, unknown: {unknown}; write [] if no task is affected")
    completed, ongoing = data["invalidates_completed"], data["interrupts_ongoing"]
    if not isinstance(completed, (list, tuple)) or not isinstance(ongoing, (list, tuple)):
        raise SpecError("invalidates_completed and interrupts_ongoing must be lists")
    event = Disruption(**(data | {
        "invalidates_completed": tuple(completed), "interrupts_ongoing": tuple(ongoing),
    }))
    if event.type not in ("delay", "absence", "equipment"):
        raise SpecError(f"unknown disruption type {event.type!r}")
    targets = spec.tasks if event.type == "delay" else spec.resources
    if event.target not in targets:
        raise SpecError(f"unknown target {event.target!r} for {event.type}")
    for name in ("known_day", "start_day", "duration"):
        if not is_int(getattr(event, name), 1):
            raise SpecError(f"{name} must be an integer >= 1")
    for task_id in event.invalidates_completed + event.interrupts_ongoing:
        if task_id not in spec.tasks:
            raise SpecError(f"unknown affected task {task_id}")
    both = set(event.invalidates_completed) & set(event.interrupts_ongoing)
    if both:
        raise SpecError(f"tasks cannot be both completed and ongoing: {sorted(both)}")
    return event
