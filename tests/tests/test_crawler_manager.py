from unittest.mock import patch

from app.crawler import CrawlManager
from app.models import FetchResult
from app.state import AppState


HTML_BY_URL = {
    "https://example.com/": """
    <html>
        <head><title>Home</title></head>
        <body>
            <p>root page</p>
            <a href="/a">A</a>
            <a href="/b">B</a>
        </body>
    </html>
    """,
    "https://example.com/a": """
    <html>
        <head><title>Page A</title></head>
        <body>
            <p>alpha python</p>
            <a href="/c">C</a>
        </body>
    </html>
    """,
    "https://example.com/b": """
    <html>
        <head><title>Page B</title></head>
        <body>
            <p>beta search</p>
        </body>
    </html>
    """,
    "https://example.com/c": """
    <html>
        <head><title>Page C</title></head>
        <body>
            <p>gamma crawler</p>
        </body>
    </html>
    """,
}


def fake_fetch_page(url, timeout=5):
    html = HTML_BY_URL.get(url)
    if html is None:
        return FetchResult(
            requested_url=url,
            final_url=url,
            status_code=404,
            content_type="text/html",
            body="",
            error="HTTP error: 404",
        )

    return FetchResult(
        requested_url=url,
        final_url=url,
        status_code=200,
        content_type="text/html",
        body=html,
        error="",
    )


def test_crawl_manager_respects_max_depth():
    state = AppState()
    manager = CrawlManager(state=state, max_depth=1, max_workers=2, queue_size=10)

    with patch("app.crawler.fetch_page", side_effect=fake_fetch_page):
        manager.run("https://example.com/")

    stats = state.get_stats()

    assert state.visited_count() == 3
    assert stats.indexed_count == 3
    assert stats.processed_count == 3


def test_crawl_manager_can_find_indexed_content():
    state = AppState()
    manager = CrawlManager(state=state, max_depth=2, max_workers=2, queue_size=10)

    with patch("app.crawler.fetch_page", side_effect=fake_fetch_page):
        manager.run("https://example.com/")

    results = state.search(["crawler"])
    assert len(results) == 1
    assert results[0].relevant_url == "https://example.com/c"


def test_crawl_manager_avoids_duplicate_visits():
    state = AppState()
    manager = CrawlManager(state=state, max_depth=2, max_workers=2, queue_size=10)

    duplicated_html = """
    <html>
        <head><title>Dup Root</title></head>
        <body>
            <a href="/a">A1</a>
            <a href="/a">A2</a>
        </body>
    </html>
    """

    def duplicate_fetch(url, timeout=5):
        if url == "https://example.com/":
            return FetchResult(
                requested_url=url,
                final_url=url,
                status_code=200,
                content_type="text/html",
                body=duplicated_html,
                error="",
            )

        return FetchResult(
            requested_url=url,
            final_url=url,
            status_code=200,
            content_type="text/html",
            body="""
            <html><head><title>A</title></head><body>alpha</body></html>
            """,
            error="",
        )

    with patch("app.crawler.fetch_page", side_effect=duplicate_fetch):
        manager.run("https://example.com/")

    assert state.visited_count() == 2


def test_crawl_manager_sets_throttled_when_queue_is_full():
    state = AppState()
    manager = CrawlManager(state=state, max_depth=1, max_workers=1, queue_size=1)

    crowded_html = """
    <html>
        <head><title>Crowded</title></head>
        <body>
            <a href="/a">A</a>
            <a href="/b">B</a>
            <a href="/c">C</a>
        </body>
    </html>
    """

    def crowded_fetch(url, timeout=5):
        if url == "https://example.com/":
            return FetchResult(
                requested_url=url,
                final_url=url,
                status_code=200,
                content_type="text/html",
                body=crowded_html,
                error="",
            )

        return FetchResult(
            requested_url=url,
            final_url=url,
            status_code=200,
            content_type="text/html",
            body="<html><head><title>Child</title></head><body>child</body></html>",
            error="",
        )

    with patch("app.crawler.fetch_page", side_effect=crowded_fetch):
        manager.run("https://example.com/")

    stats = state.get_stats()
    assert stats.throttled is True or stats.dropped_count > 0