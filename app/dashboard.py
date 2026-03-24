import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from app.crawler import CrawlManager
from app.search import search_pages
from app.state import AppState


HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <title>Google in a Day Dashboard</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 24px;
            max-width: 900px;
        }
        h1 {
            margin-bottom: 8px;
        }
        .section {
            border: 1px solid #ccc;
            padding: 16px;
            margin-bottom: 16px;
            border-radius: 8px;
        }
        label {
            display: inline-block;
            width: 120px;
            margin-bottom: 8px;
        }
        input {
            padding: 6px;
            margin-bottom: 8px;
            width: 320px;
        }
        button {
            padding: 8px 14px;
            cursor: pointer;
        }
        pre {
            background: #f5f5f5;
            padding: 12px;
            border-radius: 6px;
            overflow-x: auto;
        }
        .result {
            padding: 8px 0;
            border-bottom: 1px solid #eee;
        }
        .muted {
            color: #666;
        }
    </style>
</head>
<body>
    <h1>Google in a Day Dashboard</h1>
    <p class="muted">Simple real-time crawler and search dashboard.</p>

    <div class="section">
        <h2>Start Crawl</h2>
        <div>
            <label for="crawlUrl">Origin URL</label>
            <input id="crawlUrl" type="text" value="https://example.com/" />
        </div>
        <div>
            <label for="crawlDepth">Max Depth</label>
            <input id="crawlDepth" type="number" value="1" min="0" max="5" />
        </div>
        <button onclick="startCrawl()">Start Crawl</button>
        <pre id="crawlStatus">Idle</pre>
    </div>

    <div class="section">
        <h2>Stats</h2>
        <pre id="statsBox">Loading...</pre>
    </div>

    <div class="section">
        <h2>Search</h2>
        <div>
            <label for="searchQuery">Query</label>
            <input id="searchQuery" type="text" value="example" />
        </div>
        <button onclick="runSearch()">Search</button>
        <div id="searchResults"></div>
    </div>

    <script>
        async function fetchStats() {
            try {
                const response = await fetch('/stats');
                const data = await response.json();
                document.getElementById('statsBox').textContent =
                    JSON.stringify(data, null, 2);
            } catch (error) {
                document.getElementById('statsBox').textContent =
                    'Failed to load stats: ' + error;
            }
        }

        async function startCrawl() {
            const url = document.getElementById('crawlUrl').value.trim();
            const depth = document.getElementById('crawlDepth').value.trim();

            try {
                const response = await fetch(
                    '/crawl?url=' + encodeURIComponent(url) + '&depth=' + encodeURIComponent(depth),
                    { method: 'POST' }
                );

                const data = await response.json();
                document.getElementById('crawlStatus').textContent =
                    JSON.stringify(data, null, 2);

                fetchStats();
            } catch (error) {
                document.getElementById('crawlStatus').textContent =
                    'Failed to start crawl: ' + error;
            }
        }

        async function runSearch() {
            const query = document.getElementById('searchQuery').value.trim();

            try {
                const response = await fetch('/search?q=' + encodeURIComponent(query));
                const data = await response.json();

                const container = document.getElementById('searchResults');
                container.innerHTML = '';

                if (!data.results || data.results.length === 0) {
                    container.innerHTML = '<p>No results.</p>';
                    return;
                }

                data.results.forEach((item) => {
                    const div = document.createElement('div');
                    div.className = 'result';
                    div.innerHTML =
                        '<div><strong>' + item.relevant_url + '</strong></div>' +
                        '<div>origin_url: ' + item.origin_url + '</div>' +
                        '<div>depth: ' + item.depth + ' | score: ' + item.score + '</div>';
                    container.appendChild(div);
                });
            } catch (error) {
                document.getElementById('searchResults').innerHTML =
                    '<p>Search failed: ' + error + '</p>';
            }
        }

        fetchStats();
        setInterval(fetchStats, 1500);
    </script>
</body>
</html>
"""


class DashboardHandler(BaseHTTPRequestHandler):
    app_state = None
    crawl_lock = threading.Lock()
    crawl_thread = None

    def _send_json(self, payload, status_code=200):
        body = json.dumps(payload).encode("utf-8")

        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, html, status_code=200):
        body = html.encode("utf-8")

        self.send_response(status_code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/":
            self._send_html(HTML_PAGE)
            return

        if parsed.path == "/health":
            self._send_json({"status": "ok"})
            return

        if parsed.path == "/stats":
            stats = self.app_state.get_stats()
            payload = {
                "started": self.app_state.started,
                "visited_count": self.app_state.visited_count(),
                "queued_count": stats.queued_count,
                "processed_count": stats.processed_count,
                "indexed_count": stats.indexed_count,
                "dropped_count": stats.dropped_count,
                "queue_depth": stats.queue_depth,
                "throttled": stats.throttled,
            }
            self._send_json(payload)
            return

        if parsed.path == "/search":
            q_params = parse_qs(parsed.query)
            query = q_params.get("query", q_params.get("q", [""]))[0]
            results = search_pages(self.app_state, query)

            payload = {
                "query": query,
                "count": len(results),
                "results": [
                    {
                        "relevant_url": item.relevant_url,
                        "origin_url": item.origin_url,
                        "depth": item.depth,
                        "frequency": item.frequency,
                        "score": item.score,
                    }
                    for item in results
                ],
            }
            self._send_json(payload)
            return

        self._send_json({"error": "Not found"}, status_code=404)

    def do_POST(self):
        parsed = urlparse(self.path)

        if parsed.path != "/crawl":
            self._send_json({"error": "Not found"}, status_code=404)
            return

        params = parse_qs(parsed.query)
        origin_url = params.get("url", [""])[0].strip()
        depth_value = params.get("depth", ["1"])[0].strip()

        if not origin_url:
            self._send_json({"error": "Missing url parameter"}, status_code=400)
            return

        try:
            max_depth = int(depth_value)
        except ValueError:
            self._send_json({"error": "Invalid depth parameter"}, status_code=400)
            return

        with self.crawl_lock:
            if self.crawl_thread is not None and self.crawl_thread.is_alive():
                self._send_json({"error": "Crawl already in progress"}, status_code=409)
                return

            manager = CrawlManager(state=self.app_state, max_depth=max_depth)

            def run_crawl():
                try:
                    manager.run(origin_url)
                except Exception as e:
                    import traceback
                    traceback.print_exc()

            self.crawl_thread = threading.Thread(target=run_crawl, daemon=True)
            self.crawl_thread.start()

        self._send_json(
            {
                "status": "started",
                "url": origin_url,
                "depth": max_depth,
            },
            status_code=202,
        )

    def log_message(self, format, *args):
        return


def run_dashboard_server(state: AppState, host="127.0.0.1", port=8000):
    DashboardHandler.app_state = state
    server = ThreadingHTTPServer((host, port), DashboardHandler)
    print("Dashboard running at http://{0}:{1}".format(host, port))
    server.serve_forever()