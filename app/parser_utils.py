from html.parser import HTMLParser
from typing import List
from urllib.parse import urljoin, urlparse, urlunparse


def normalize_url(url: str) -> str:
    url = (url or "").strip()
    if not url:
        return ""

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        return ""

    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()
    path = parsed.path or "/"

    normalized = urlunparse((scheme, netloc, path, "", parsed.query, ""))
    return normalized


def resolve_url(base_url: str, candidate_url: str) -> str:
    candidate_url = (candidate_url or "").strip()
    if not candidate_url:
        return ""

    lowered = candidate_url.lower()
    if lowered.startswith("javascript:"):
        return ""
    if lowered.startswith("mailto:"):
        return ""
    if lowered.startswith("tel:"):
        return ""

    absolute = urljoin(base_url, candidate_url)
    return normalize_url(absolute)


class PageParser(HTMLParser):
    def __init__(self, base_url: str) -> None:
        super().__init__()
        self.base_url = base_url
        self.links = []
        self.title_parts = []
        self.text_parts = []

        self._in_title = False
        self._ignored_tag_stack = []

    def handle_starttag(self, tag, attrs) -> None:
        tag_name = tag.lower()

        if tag_name == "a":
            href_value = None
            for key, value in attrs:
                if key.lower() == "href":
                    href_value = value
                    break

            if href_value is not None:
                resolved = resolve_url(self.base_url, href_value)
                if resolved:
                    self.links.append(resolved)

        if tag_name == "title":
            self._in_title = True

        if tag_name in ("script", "style"):
            self._ignored_tag_stack.append(tag_name)

    def handle_endtag(self, tag) -> None:
        tag_name = tag.lower()

        if tag_name == "title":
            self._in_title = False

        if tag_name in ("script", "style") and self._ignored_tag_stack:
            self._ignored_tag_stack.pop()

    def handle_data(self, data) -> None:
        text = " ".join((data or "").split())
        if not text:
            return

        if self._in_title:
            self.title_parts.append(text)

        if not self._ignored_tag_stack:
            self.text_parts.append(text)


def deduplicate_links(links: List[str]) -> List[str]:
    unique_links = []
    seen = set()

    for link in links:
        if link not in seen:
            seen.add(link)
            unique_links.append(link)

    return unique_links


def extract_links(html: str, base_url: str) -> List[str]:
    parser = PageParser(base_url)
    parser.feed(html)
    return deduplicate_links(parser.links)


def extract_title_and_text(html: str, base_url: str):
    parser = PageParser(base_url)
    parser.feed(html)

    title = " ".join(parser.title_parts).strip()
    text = " ".join(parser.text_parts).strip()
    links = deduplicate_links(parser.links)

    return title, text, links