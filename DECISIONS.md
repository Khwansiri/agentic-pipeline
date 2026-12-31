# Decisions

## Approved by the owner, 2026-12-31

| Decision | Reason | Alternative rejected |
|---|---|---|
| Maximum waits are hard constraints | Represents owner-defined limits between growth and subsequent tasks. | Leaving them out of the first version |
| About 10 learning cases, frozen, then 20 unseen cases per condition (10 if short of time) | Tests transfer, not repetition | Learning during the test |
| First memory version supplies all learning episodes | Establishes a simple memory baseline before evaluating retrieval selection. | Retrieval selection from the start |
| Private evaluator, hidden cases, and real learning episodes remain outside the public repository and coding agent's accessible workspace. | Prevents leaks and treats conditions alike | Private rules in the public checker |
| Event consequences are explicit | Culture survival must not be guessed | Inferring loss from an outage |
| One episode per attempt, linked by disruption ID | Preserves each proposal and its verdict separately, with attempts linked by disruption ID. | One episode per disruption |
| First proposal saved before feedback or retries | Protects the headline metric | Saving only the final proposal |

### Approved definitions

- **Waiting days:** `wait = successor.start_day - predecessor.finish_day - 1`. A limit of zero requires the successor to start the next day.
- **Invalidation and interruption:** invalidation of completed work and interruption of ongoing work are recorded separately.
- **Event days:** `known_day` controls when the agent learns about an event. `start_day` describes when its effect begins.
- **Validity:** `public_valid` and `private_valid` are recorded separately. Overall validity is false if either fails, true only if both pass, and otherwise undetermined. Missing required constraint values must not silently count as a pass.

## Unresolved

| Item | Needed before |
|---|---|
| `start_weekday` | Weekday rules and final cases |
| `max_wait_after` for tasks 6, 9 and 11 | Final cases |
| Repetition behavior after completed work is invalidated | Checker support for these events |
| What follows an interruption of ongoing work | Checker support for these events |
| Effect of either on downstream tasks | Checker support for these events |
| How undetermined results are reported in the headline metric | Experiment |
| Model and API | Proposer |

## Assumptions, not approved

A4, A5, A7 and A8 were replaced by the approved definitions and unresolved items above.

| ID | Assumption |
|---|---|
| A1 | The 12 task durations are drafts |
| A2 | Each resource has a capacity of 1 |
| A3 | Tasks cannot be paused |
| A6 | A maximum wait applies to every direct successor |
