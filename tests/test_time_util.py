"""time_util 单元测试。"""

from unittest.mock import MagicMock

import pytest

from app.types.enum_types import TimezoneName
from app.utils.time_util import get_remaining_seconds_in_day


def test_remaining_seconds_shanghai():
    seconds = get_remaining_seconds_in_day(TimezoneName.SHANGHAI)
    assert isinstance(seconds, int)
    assert 0 <= seconds <= 86400


def test_remaining_seconds_utc():
    seconds = get_remaining_seconds_in_day(TimezoneName.UTC)
    assert isinstance(seconds, int)
    assert 0 <= seconds <= 86400


def test_remaining_seconds_default_is_utc():
    """默认参数等价于 UTC。"""
    assert get_remaining_seconds_in_day() == get_remaining_seconds_in_day(TimezoneName.UTC)


def test_unknown_timezone_raises():
    fake = MagicMock()
    fake.value = "Invalid/Zone"
    with pytest.raises(ValueError, match="未知时区"):
        get_remaining_seconds_in_day(fake)
