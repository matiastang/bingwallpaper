"""异常处理器测试。"""

from unittest.mock import MagicMock

from starlette.exceptions import HTTPException

from app.errors.app_error import appExceptionHandler
from app.errors.http_error import httpExceptionHandler
from app.errors.validation_error import translate


async def test_http_error_404():
    resp = await httpExceptionHandler(MagicMock(), HTTPException(status_code=404))
    assert resp.status_code == 200
    assert "接口路由不存在" in resp.body.decode("utf-8")


async def test_http_error_405():
    resp = await httpExceptionHandler(MagicMock(), HTTPException(status_code=405))
    assert resp.status_code == 200
    assert "请求方式错误" in resp.body.decode("utf-8")


async def test_http_error_other_falls_through():
    exc = HTTPException(status_code=500, detail="boom")
    resp = await httpExceptionHandler(MagicMock(), exc)
    assert resp.status_code == 200
    assert "boom" in resp.body.decode("utf-8")


async def test_app_error_returns_cors_headers():
    resp = await appExceptionHandler(MagicMock(), RuntimeError("crash"))
    assert resp.status_code == 200
    assert resp.headers["access-control-allow-origin"] == "*"
    assert "系统运行异常" in resp.body.decode("utf-8")


def test_translate_unknown_type_returns_empty():
    # errType 不在模板字典、fieldName 不命中关键词 → 返回空串
    assert translate("__no_such_field__", "__no_such_type__", {}) == ""
