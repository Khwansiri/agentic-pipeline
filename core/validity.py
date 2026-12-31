"""Three-valued validity: True, False, or None for undetermined."""
from collections.abc import Iterable
from dataclasses import dataclass


def combine(checks: Iterable[bool | None]) -> bool | None:
    """False if any check fails, True only if all pass, otherwise undetermined.

    No checks at all is undetermined: nothing was verified.
    """
    results = list(checks)
    if any(result is False for result in results):
        return False
    if not results or any(result is None for result in results):
        return None
    return True


@dataclass(frozen=True)
class Validity:
    public_valid: bool | None
    private_valid: bool | None

    @property
    def overall(self) -> bool | None:
        return combine((self.public_valid, self.private_valid))
