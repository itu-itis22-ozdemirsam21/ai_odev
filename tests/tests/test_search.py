from app.models import CrawledPage
from app.search import index_page, search_pages, tokenize_text
from app.state import AppState


def test_tokenize_text_basic():
    tokens = tokenize_text("Hello, Search Engine! Python-101")
    assert tokens == ["hello", "search", "engine", "python", "101"]


def test_search_pages_empty_query():
    state = AppState()
    assert search_pages(state, "") == []
    assert search_pages(state, "   ") == []


def test_index_page_and_search():
    state = AppState()

    page1 = CrawledPage(
        url="https://example.com/python",
        origin_url="https://example.com",
        depth=0,
        title="Python Search",
        text="Python search engine tutorial",
        links=[],
    )

    page2 = CrawledPage(
        url="https://example.com/java",
        origin_url="https://example.com",
        depth=1,
        title="Java Guide",
        text="Java tutorial only",
        links=[],
    )

    index_page(state, page1)
    index_page(state, page2)

    results = search_pages(state, "python search")

    assert len(results) >= 1
    assert results[0].relevant_url == "https://example.com/python"
    assert results[0].origin_url == "https://example.com"
    assert results[0].depth == 0
    assert results[0].score > 0


def test_title_tokens_have_higher_weight():
    state = AppState()

    strong_page = CrawledPage(
        url="https://example.com/strong",
        origin_url="https://example.com",
        depth=0,
        title="Distributed Systems",
        text="small body text",
        links=[],
    )

    weak_page = CrawledPage(
        url="https://example.com/weak",
        origin_url="https://example.com",
        depth=1,
        title="Other Title",
        text="distributed systems distributed systems",
        links=[],
    )

    index_page(state, strong_page)
    index_page(state, weak_page)

    results = search_pages(state, "distributed systems")

    assert len(results) == 2
    assert results[0].relevant_url == "https://example.com/strong"