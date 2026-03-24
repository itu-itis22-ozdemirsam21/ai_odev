import threading
from queue import Empty, Full, Queue
from typing import Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.config import DEFAULT_IDLE_TIMEOUT, DEFAULT_QUEUE_SIZE, DEFAULT_MAX_WORKERS
from app.indexer import build_crawled_page
from app.models import FetchResult, QueueItem
from app.parser_utils import normalize_url
from app.search import index_page
from app.state import AppState


DEFAULT_USER_AGENT = "GoogleInADayBot/1.0"
DEFAULT_TIMEOUT = 5


def fetch_page(url: str, timeout: int = DEFAULT_TIMEOUT) -> FetchResult:
    request = Request(
        url,
        headers={
            "User-Agent": DEFAULT_USER_AGENT,
        },
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            status_code = getattr(response, "status", 200)
            final_url = response.geturl()
            content_type = response.headers.get("Content-Type", "")

            if "text/html" not in content_type.lower():
                return FetchResult(
                    requested_url=url,
                    final_url=final_url,
                    status_code=status_code,
                    content_type=content_type,
                    body="",
                    error="Non-HTML content",
                )

            raw_body = response.read()
            charset = response.headers.get_content_charset() or "utf-8"
            body = raw_body.decode(charset, errors="replace")

            return FetchResult(
                requested_url=url,
                final_url=final_url,
                status_code=status_code,
                content_type=content_type,
                body=body,
                error="",
            )

    except HTTPError as exc:
        return FetchResult(
            requested_url=url,
            final_url=url,
            status_code=exc.code,
            content_type="",
            body="",
            error="HTTP error: {0}".format(exc),
        )
    except URLError as exc:
        return FetchResult(
            requested_url=url,
            final_url=url,
            status_code=0,
            content_type="",
            body="",
            error="URL error: {0}".format(exc),
        )
    except Exception as exc:
        return FetchResult(
            requested_url=url,
            final_url=url,
            status_code=0,
            content_type="",
            body="",
            error="Unexpected error: {0}".format(exc),
        )


class CrawlManager:
    def __init__(
        self,
        state: AppState,
        max_depth: int,
        max_workers: int = DEFAULT_MAX_WORKERS,
        queue_size: int = DEFAULT_QUEUE_SIZE,
        idle_timeout: float = DEFAULT_IDLE_TIMEOUT,
    ) -> None:
        self.state = state
        self.max_depth = max_depth
        self.max_workers = max_workers
        self.idle_timeout = idle_timeout
        self.queue = Queue(maxsize=queue_size)

        self._active_count = 0
        self._active_lock = threading.Lock()
        self._workers = []

    def enqueue(self, item: QueueItem) -> bool:
        normalized = normalize_url(item.url)
        if not normalized:
            self.state.increment_dropped(1)
            return False

        candidate = QueueItem(
            url=normalized,
            origin_url=item.origin_url,
            depth=item.depth,
        )

        if candidate.depth > self.max_depth:
            self.state.increment_dropped(1)
            return False

        if not self.state.add_visited(candidate.url):
            self.state.increment_dropped(1)
            return False

        try:
            self.queue.put(candidate, block=False)
            self.state.increment_queued(1)
            self.state.set_throttled(False)
            return True
        except Full:
            self.state.set_throttled(True)
            self.state.increment_dropped(1)
            return False

    def run(self, origin_url: str) -> None:
        normalized_origin = normalize_url(origin_url)
        if not normalized_origin:
            raise ValueError("Invalid origin URL")

        self.state.mark_started()
        self.enqueue(
            QueueItem(
                url=normalized_origin,
                origin_url=normalized_origin,
                depth=0,
            )
        )

        self._workers = []
        for _ in range(self.max_workers):
            worker = threading.Thread(target=self.worker_loop, daemon=True)
            worker.start()
            self._workers.append(worker)

        for worker in self._workers:
            worker.join()

    def worker_loop(self) -> None:
        while True:
            try:
                item = self.queue.get(timeout=self.idle_timeout)
            except Empty:
                with self._active_lock:
                    if self.queue.empty() and self._active_count == 0:
                        break
                continue

            self.state.decrease_queue_depth(1)

            with self._active_lock:
                self._active_count += 1

            try:
                self.process_item(item)
                self.state.increment_processed(1)
            finally:
                with self._active_lock:
                    self._active_count -= 1
                self.queue.task_done()

    def process_item(self, item: QueueItem) -> Optional[str]:
        result = fetch_page(item.url)

        if result.error:
            return result.error

        page = build_crawled_page(
            url=result.final_url or item.url,
            origin_url=item.origin_url,
            depth=item.depth,
            html=result.body,
        )

        index_page(self.state, page)

        next_depth = item.depth + 1
        if next_depth > self.max_depth:
            return ""

        for link in page.links:
            self.enqueue(
                QueueItem(
                    url=link,
                    origin_url=item.origin_url,
                    depth=next_depth,
                )
            )

        return ""