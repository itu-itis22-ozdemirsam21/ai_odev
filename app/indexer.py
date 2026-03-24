from app.models import CrawledPage
from app.parser_utils import extract_title_and_text


def build_crawled_page(url: str, origin_url: str, depth: int, html: str) -> CrawledPage:
    title, text, links = extract_title_and_text(html, url)

    return CrawledPage(
        url=url,
        origin_url=origin_url,
        depth=depth,
        title=title,
        text=text,
        links=links,
    )