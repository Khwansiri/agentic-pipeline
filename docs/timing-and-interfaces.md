# Timing and interfaces

## Days

- Days are whole calendar days. Weekends count. Day 1 is the first project day.
- The finish day is included: `finish_day = start_day + duration - 1`.
- A task starts after the finish day of all its predecessors.

## Waiting days

`wait = successor.start_day - predecessor.finish_day - 1`

| Predecessor finishes | Successor starts | Wait |
|---|---|---|
| Day 9 | Day 10 | 0 |
| Day 9 | Day 11 | 1 |
| Day 9 | Day 12 | 2 |

A limit of zero requires the successor to start the next day. The numerical limits are unresolved. Until they are set, the wait check returns undetermined, never a pass.

## Disruptions

| Field | Meaning |
|---|---|
| `disruption_id` | Links all attempts on the same event |
| `type` | `delay`, `absence` or `equipment` |
| `target` | Task ID for a delay, resource name otherwise |
| `known_day` | Day the agent learns about the event |
| `start_day` | Day its effect begins |
| `duration` | Extra days for a delay, unavailable days otherwise |
| `invalidates_completed` | Finished tasks whose result is lost |
| `interrupts_ongoing` | Tasks stopped while in progress |

The last two are required, even when empty. Nothing is inferred from an outage.

What happens after an invalidation or interruption is unresolved: whether the task repeats, resumes or restarts, and whether later tasks are affected. Events that list such tasks can be loaded, but `require_resolved()` rejects them for final cases.

## Validity

| `public_valid` | `private_valid` | Overall |
|---|---|---|
| Either is `false` | | `false` |
| `true` | `true` | `true` |
| Anything else | | undetermined (`null`) |

Both values are recorded separately. A missing required value never counts as a pass.

## Evaluator

    python -m examples.example_evaluator request.json result.json

The request holds the attempt, disruption and proposal, but not whether memory was used. The result holds `private_valid` (`true`, `false` or `null`) and optional `feedback`, released for learning cases only.

The private evaluator, its results, hidden cases and real learning episodes stay outside this repository.
