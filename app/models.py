from dataclasses import dataclass, field
from typing import List


@dataclass
class QueueItem:
    url: str
    origin_url: str
    depth: int


@dataclass
class CrawledPage:
    url: str
    origin_url: str
    depth: int
    title: str
    text: str
    links: List[str] = field(default_factory=list)


@dataclass
class SearchResult:
    relevant_url: str
    origin_url: str
    depth: int
    frequency: int
    score: int


@dataclass
class CrawlStats:
    queued_count: int = 0
    processed_count: int = 0
    indexed_count: int = 0
    dropped_count: int = 0
    queue_depth: int = 0
    throttled: bool = False

@dataclass
class FetchResult:
    requested_url: str
    final_url: str
    status_code: int
    content_type: str
    body: str
    error: str = ""    