import pytest

from core.timing import wait_within_limit
from core.validity import Validity, combine


@pytest.mark.parametrize("public,private,overall", [
    (True, True, True),
    (True, False, False), (False, True, False), (False, False, False),
    (False, None, False), (None, False, False),
    (True, None, None), (None, True, None), (None, None, None),
])
def test_overall_validity(public, private, overall):
    assert Validity(public, private).overall is overall


def test_no_checks_is_not_a_pass():
    assert combine([]) is None


@pytest.mark.parametrize("next_start,limit,expected", [
    (10, 0, True), (11, 0, False), (12, 2, True), (13, 2, False),
    (10, None, None), (9, None, False),
])
def test_wait_limit(next_start, limit, expected):
    assert wait_within_limit(9, next_start, limit) is expected
