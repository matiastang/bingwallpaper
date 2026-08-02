"""wallpaper_types 单元测试。"""

import pytest
from pydantic import ValidationError

from app.types.wallpaper_types import BingWallpaperImage


def _valid_data(**overrides):
    data = {
        "startdate": "20240101",
        "fullstartdate": "202401010000",
        "enddate": "20240102",
        "url": "/th?id=OHR.Fake_ZH-CN123_1920x1080.jpg",
        "urlbase": "/oh",
        "copyright": "copyright text",
        "copyrightlink": "/cl",
        "title": "title",
        "quiz": "/q",
        "wp": True,
        "hsh": "abc123",
        "drk": 0,
        "top": 0,
        "bot": 0,
        "hs": [],
    }
    data.update(overrides)
    return data


def test_valid_construction():
    img = BingWallpaperImage(**_valid_data())
    assert img.url == "/th?id=OHR.Fake_ZH-CN123_1920x1080.jpg"
    assert img.wp is True
    assert img.hs == []


def test_url_must_start_with_slash():
    with pytest.raises(ValidationError):
        BingWallpaperImage(**_valid_data(url="https://invalid.example.com/x.jpg"))


def test_missing_required_field_raises():
    data = _valid_data()
    data.pop("title")
    with pytest.raises(ValidationError):
        BingWallpaperImage(**data)
