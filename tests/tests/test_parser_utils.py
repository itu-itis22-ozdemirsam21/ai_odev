from app.parser_utils import extract_links, normalize_url, resolve_url
from app.parser_utils import extract_title_and_text


def test_normalize_url_removes_fragment():
    url = "https://Example.com/path/page.html?x=1#section"
    assert normalize_url(url) == "https://example.com/path/page.html?x=1"


def test_normalize_url_rejects_non_http():
    assert normalize_url("mailto:test@example.com") == ""
    assert normalize_url("javascript:void(0)") == ""


def test_resolve_relative_url():
    base = "https://example.com/docs/index.html"
    candidate = "../about.html"
    assert resolve_url(base, candidate) == "https://example.com/about.html"


def test_extract_links_filters_invalid_and_deduplicates():
    html = """
    <html>
        <body>
            <a href="/a">A</a>
            <a href="https://example.com/b#frag">B</a>
            <a href="javascript:void(0)">JS</a>
            <a href="mailto:test@example.com">Mail</a>
            <a href="/a">A again</a>
        </body>
    </html>
    """
    links = extract_links(html, "https://example.com/start")

    assert links == [
        "https://example.com/a",
        "https://example.com/b",
    ]


def test_extract_links_handles_absolute_and_relative():
    html = """
    <a href="page1.html">Page 1</a>
    <a href="/root/page2.html">Page 2</a>
    """
    links = extract_links(html, "https://example.com/docs/index.html")

    assert links == [
        "https://example.com/docs/page1.html",
        "https://example.com/root/page2.html",
    ]
def test_extract_title_and_text_basic():
    html = """
    <html>
        <head>
            <title>Example Title</title>
            <style>.hidden { color: red; }</style>
        </head>
        <body>
            <h1>Hello World</h1>
            <p>This is a test page.</p>
            <script>console.log("ignore me")</script>
            <a href="/next">Next</a>
        </body>
    </html>
    """

    title, text, links = extract_title_and_text(html, "https://example.com/start")

    assert title == "Example Title"
    assert "Hello World" in text
    assert "This is a test page." in text
    assert "ignore me" not in text
    assert "color: red" not in text
    assert links == ["https://example.com/next"]


def test_extract_title_and_text_without_title():
    html = """
    <html>
        <body>
            <p>No title here.</p>
        </body>
    </html>
    """

    title, text, links = extract_title_and_text(html, "https://example.com")

    assert title == ""
    assert "No title here." in text
    assert links == []