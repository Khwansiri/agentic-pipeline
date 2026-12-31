# agentic-pipeline

**Work in progress.** Does memory help an LLM repair a disrupted schedule?

One loop: spec → propose → check → score → store episode → retrieve → propose again.

## First use case

A fictional 12-task cell culture schedule. It covers scheduling only, with no laboratory protocol. Growth steps have owner-defined limits on the wait before the next task.

## Planned experiment

1. Learn from about 10 disruptions, then freeze those episodes.
2. Test 20 unseen disruptions, with and without memory.
3. Compare the share of valid first proposals.

Public and private validity are recorded separately. The private rules are withheld until the experiment ends, then published with the results.

## Status

| Part | State |
|---|---|
| Spec, event format, day counting, validity logic, evaluator interface | Built and tested |
| Checker, scorer, proposer, memory, experiment | Not built |

## Run the tests

    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python -m pytest

See [docs/timing-and-interfaces.md](docs/timing-and-interfaces.md) and [DECISIONS.md](DECISIONS.md).
