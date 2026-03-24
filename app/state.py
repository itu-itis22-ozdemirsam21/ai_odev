from __future__ import annotations

from collections import defaultdict
from threading import Lock
from typing import DefaultDict

from app.models import CrawlStats, SearchResult
from app.storage import FlatStorage


class AppState:
    def __init__(self) -> None:
        self.started = False

        self._visited_lock = Lock()
        self._index_lock = Lock()
        self._stats_lock = Lock()

        self._index: DefaultDict[str, list[dict]] = defaultdict(list)
        self._stats = CrawlStats()
        self.storage = FlatStorage()
        self._visited = self.storage.load_visited()
        self._load_from_storage()

    def _load_from_storage(self) -> None:
        import string
        for letter in string.ascii_lowercase:
            lines = self.storage.read_file(letter)
            for line in lines:
                parts = line.split(" ")
                if len(parts) >= 5:
                    token = parts[0]
                    entry = {
                        "relevant_url": parts[1],
                        "origin_url": parts[2],
                        "depth": int(parts[3]),
                        "score": int(parts[4]),
                    }
                    self._index[token].append(entry)

    def mark_started(self) -> None:
        with self._stats_lock:
            self.started = True

    def has_visited(self, url: str) -> bool:
        with self._visited_lock:
            return url in self._visited

    def add_visited(self, url: str) -> bool:
        with self._visited_lock:
            if url in self._visited:
                return False
            self._visited.add(url)
            self.storage.add_visited(url)
            return True

    def visited_count(self) -> int:
        with self._visited_lock:
            return len(self._visited)

    def add_index_entry(
        self,
        token: str,
        relevant_url: str,
        origin_url: str,
        depth: int,
        score: int,
    ) -> None:
        entry = {
            "relevant_url": relevant_url,
            "origin_url": origin_url,
            "depth": depth,
            "score": score,
        }
        with self._index_lock:
            self._index[token].append(entry)
            self.storage.add_index_entry(token, relevant_url, origin_url, depth, score)

    def search(self, query_tokens: list[str]) -> list[SearchResult]:
        aggregated: dict[tuple[str, str, int], int] = {}

        with self._index_lock:
            for token in query_tokens:
                for entry in self._index.get(token, []):
                    key = (
                        entry["relevant_url"],
                        entry["origin_url"],
                        entry["depth"],
                    )
                    aggregated[key] = aggregated.get(key, 0) + int(entry["score"])

        results = []
        for key, total_freq in aggregated.items():
            depth = key[2]
            final_score = (total_freq * 10) + 1000 - (depth * 5)
            results.append(
                SearchResult(
                    relevant_url=key[0],
                    origin_url=key[1],
                    depth=depth,
                    frequency=total_freq,
                    score=final_score,
                )
            )

        results.sort(key=lambda item: (-item.score, item.relevant_url))
        return results

    def increment_queued(self, amount: int = 1) -> None:
        with self._stats_lock:
            self._stats.queued_count += amount
            self._stats.queue_depth += amount

    def increment_processed(self, amount: int = 1) -> None:
        with self._stats_lock:
            self._stats.processed_count += amount

    def increment_indexed(self, amount: int = 1) -> None:
        with self._stats_lock:
            self._stats.indexed_count += amount

    def increment_dropped(self, amount: int = 1) -> None:
        with self._stats_lock:
            self._stats.dropped_count += amount

    def decrease_queue_depth(self, amount: int = 1) -> None:
        with self._stats_lock:
            self._stats.queue_depth = max(0, self._stats.queue_depth - amount)

    def set_throttled(self, value: bool) -> None:
        with self._stats_lock:
            self._stats.throttled = value

    def get_stats(self) -> CrawlStats:
        with self._stats_lock:
            return CrawlStats(
                queued_count=self._stats.queued_count,
                processed_count=self._stats.processed_count,
                indexed_count=self._stats.indexed_count,
                dropped_count=self._stats.dropped_count,
                queue_depth=self._stats.queue_depth,
                throttled=self._stats.throttled,
            )