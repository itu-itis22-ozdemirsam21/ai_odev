from app.indexer import build_crawled_page


def test_build_crawled_page():
    html = """
    <html>
        <head>
            <title>Test Page</title>
        </head>
        <body>
            <p>Hello search engine</p>
            <a href="/a">A</a>
            <a href="/b">B</a>
        </body>
    </html>
    """

    page = build_crawled_page(
        url="https://example.com/start",
        origin_url="https://example.com",
        depth=1,
        html=html,
    )

    assert page.url == "https://example.com/start"
    assert page.origin_url == "https://example.com"
    assert page.depth == 1
    assert page.title == "Test Page"
    assert "Hello search engine" in page.text
    assert page.links == [
        "https://example.com/a",
        "https://example.com/b",
    ]