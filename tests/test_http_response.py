"""http_response 单元测试。"""

from app.types.response.http_response import Additional, HttpResponse, ResponseFail, ResponseSuccess


def test_response_success_defaults():
    resp = ResponseSuccess("hello")
    assert resp.code == 200
    assert resp.msg == "处理成功"
    assert resp.data == "hello"
    assert isinstance(resp.additional, Additional)
    assert isinstance(resp.additional.time, str)
    assert isinstance(resp.additional.timestamp, float)


def test_response_success_custom_msg():
    resp = ResponseSuccess("x", msg="自定义消息")
    assert resp.msg == "自定义消息"


def test_response_fail_defaults():
    resp = ResponseFail("出错了")
    assert resp.code == 500
    assert resp.msg == "出错了"
    assert resp.data is None


def test_response_fail_custom_code():
    resp = ResponseFail("not found", 404)
    assert resp.code == 404
    assert resp.data is None


def test_http_response_defaults_via_subclass():
    """HttpResponse 的 code/msg 字段默认值。"""
    resp = HttpResponse(data="d", additional=Additional(time="2026-01-01 00:00:00", timestamp=1.0))
    assert resp.code == 200
    assert resp.msg == "处理成功"
