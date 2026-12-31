# Rules for coding agents

- `core/` never imports from `usecases/` and contains no use-case terms.
- Scheduling only. Never add laboratory protocols.
- No employer, client or company data.
- Some evaluation rules are withheld on purpose. Never ask for, guess or reconstruct them.
- The private evaluator, hidden cases, real learning episodes and private results never enter this workspace. `.gitignore` is not enough.
- Never infer the consequences of an event. They must be stated in `invalidates_completed` or `interrupts_ongoing`.
- What follows an invalidation or interruption is unresolved. Never assume repetition, resumption or downstream loss.
- The agent under test sees an event only from its `known_day`.
- Keep `public_valid` and `private_valid` separate. A missing value gives `None` (undetermined), never a pass.
- Use `core/timing.py` for every day count.
- `null` in a spec means unresolved. Never replace it with a guess.
- Save the first proposal before any checker feedback or retry. Never overwrite it.
- Keep dependencies minimal and explain each one.
- Run `python -m pytest` before proposing a commit. The owner reviews and commits.
