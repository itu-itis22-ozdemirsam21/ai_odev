from unittest.mock import Mock, patch

from app.crawler import fetch_page


class FakeHeaders:
    def __init__(self, content_type, charset="utf-8"):
        self._content_type = content_type
        self._charset = charset

    def get(self, key, default=None):
        if key.lower() == "content-type":
            return self._content_type
        return default

    def get_content_charset(self):
        return self._charset


class FakeResponse:
    def __init__(self, body, final_url, status=200, content_type="text/html; charset=utf-8"):
        self._body = body
        self._final_url = final_url
        self.status = status
        self.headers = FakeHeaders(content_type)

    def geturl(self):
        return self._final_url

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


def test_fetch_page_success_html():
    fake_response = FakeResponse(
        body=b"<html><title>OK</title></html>",
        final_url="https://example.com/final",
        status=200,
        content_type="text/html; charset=utf-8",
    )

    with patch("app.crawler.urlopen", return_value=fake_response):
        result = fetch_page("https://example.com")

    assert result.requested_url == "https://example.com"
    assert result.final_url == "https://example.com/final"
    assert result.status_code == 200
    assert "text/html" in result.content_type
    assert "<html>" in result.body
    assert result.error == ""


def test_fetch_page_rejects_non_html():
    fake_response = FakeResponse(
        body=b"binary-data",
        final_url="https://example.com/file.pdf",
        status=200,
        content_type="application/pdf",
    )

    with patch("app.crawler.urlopen", return_value=fake_response):
        result = fetch_page("https://example.com/file.pdf")

    assert result.status_code == 200
    assert result.body == ""
    assert result.error == "Non-HTML content"


def test_fetch_page_handles_generic_error():
    with patch("app.crawler.urlopen", side_effect=Exception("boom")):
        result = fetch_page("https://example.com")

    assert result.status_code == 0
    assert result.body == ""
    assert "Unexpected error" in result.error