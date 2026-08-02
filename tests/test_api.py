"""路由测试（mock redis 与 Bing）。"""

import json
from unittest.mock import AsyncMock, patch

from app.types.wallpaper_types import BingWallpaperImage


def _fake_image(url="/th?id=OHR.Fake_ZH-CN123_1920x1080.jpg"):
    return BingWallpaperImage(
        startdate="20240101",
        fullstartdate="202401010000",
        enddate="20240102",
        url=url,
        urlbase="/oh",
        copyright="c",
        copyrightlink="/cl",
        title="t",
        quiz="/q",
        wp=True,
        hsh="abc",
        drk=0,
        top=0,
        bot=0,
        hs=[],
    )


async def test_test_endpoint(client):
    resp = await client.get("/test")
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert "cpu count" in body["data"]


@patch("app.router.wallpaper.api.get_bing_wallpaper", new_callable=AsyncMock)
@patch("app.utils.redis_util.set_cache", new_callable=AsyncMock)
@patch("app.utils.redis_util.get_cache", new_callable=AsyncMock)
async def test_last_no_cache_fetches_and_caches(mock_get, mock_set, mock_bing, client):
    mock_get.return_value = None
    mock_bing.return_value = [_fake_image()]
    resp = await client.get("/wallpaper/bing/last")
    assert resp.status_code == 302
    assert resp.headers["location"].startswith("https://cn.bing.com")
    mock_bing.assert_awaited_once()
    mock_set.assert_awaited_once()


@patch("app.router.wallpaper.api.get_bing_wallpaper", new_callable=AsyncMock)
@patch("app.utils.redis_util.set_cache", new_callable=AsyncMock)
@patch("app.utils.redis_util.get_cache", new_callable=AsyncMock)
async def test_last_cache_hit_skips_fetch(mock_get, mock_set, mock_bing, client):
    img = _fake_image()
    mock_get.return_value = json.dumps([img.model_dump()])
    resp = await client.get("/wallpaper/bing/last")
    assert resp.status_code == 302
    assert resp.headers["location"].startswith("https://cn.bing.com")
    mock_bing.assert_not_awaited()
    mock_set.assert_not_awaited()


@patch("app.router.wallpaper.api.get_bing_wallpaper", new_callable=AsyncMock)
@patch("app.utils.redis_util.set_cache", new_callable=AsyncMock)
@patch("app.utils.redis_util.get_cache", new_callable=AsyncMock)
async def test_last_bing_empty_returns_fail(mock_get, mock_set, mock_bing, client):
    mock_get.return_value = None
    mock_bing.return_value = []
    resp = await client.get("/wallpaper/bing/last")
    assert resp.status_code == 200
    assert resp.json()["code"] == 500


async def test_random_zero_invalid(client):
    resp = await client.get("/wallpaper/bing/random/0")
    assert resp.status_code == 200
    assert resp.json()["code"] == 400


async def test_random_too_large_invalid(client):
    resp = await client.get("/wallpaper/bing/random/9")
    assert resp.status_code == 200
    assert resp.json()["code"] == 400


@patch("app.router.wallpaper.api.get_bing_wallpaper", new_callable=AsyncMock)
@patch("app.utils.redis_util.set_cache", new_callable=AsyncMock)
@patch("app.utils.redis_util.get_cache", new_callable=AsyncMock)
async def test_random_valid_returns_302(mock_get, mock_set, mock_bing, client):
    mock_get.return_value = None
    mock_bing.return_value = [_fake_image(), _fake_image("/th?id=second.jpg")]
    resp = await client.get("/wallpaper/bing/random/3")
    assert resp.status_code == 302
    assert resp.headers["location"].startswith("https://cn.bing.com")
    mock_bing.assert_awaited_once()
