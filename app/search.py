import re
from typing import List

from app.models import CrawledPage, SearchResult
from app.state import AppState


TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9]+")


def tokenize_text(text: str) -> List[str]:
    lowered = (text or "").lower()
    return TOKEN_PATTERN.findall(lowered)


def index_page(state: AppState, page: CrawledPage) -> None:
    title_tokens = tokenize_text(page.title)
    body_tokens = tokenize_text(page.text)

    for token in title_tokens:
        state.add_index_entry(
            token=token,
            relevant_url=page.url,
            origin_url=page.origin_url,
            depth=page.depth,
            score=3,
        )

    for token in body_tokens:
        state.add_index_entry(
            token=token,
            relevant_url=page.url,
            origin_url=page.origin_url,
            depth=page.depth,
            score=1,
        )

    state.increment_indexed(1)


def search_pages(state: AppState, query: str) -> List[SearchResult]:
    tokens = tokenize_text(query)
    if not tokens:
        return []

    return state.search(tokens)