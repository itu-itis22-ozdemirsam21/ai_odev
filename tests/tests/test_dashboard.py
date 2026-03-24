import json
import threading
import time
import urllib.request

from app.dashboard import run_dashboard_server
from app.state import AppState


def get_json(url):
    with urllib.request.urlopen(url, timeout=3) as response:
        return response.status, json.loads(response.read().decode("utf-8"))


def post_json(url):
    request = urllib.request.Request(url, method="POST")
    with urllib.request.urlopen(request, timeout=3) as response:
        return response.status, json.loads(response.read().decode("utf-8"))


def test_dashboard_health_and_stats():
    state = AppState()
    state.increment_queued(2)
    state.increment_processed(1)

    server_thread = threading.Thread(
        target=run_dashboard_server,
        args=(state, "127.0.0.1", 8011),
        daemon=True,
    )
    server_thread.start()
    time.sleep(0.2)

    status, health = get_json("http://127.0.0.1:8011/health")
    assert status == 200
    assert health["status"] == "ok"

    status, stats = get_json("http://127.0.0.1:8011/stats")
    assert status == 200
    assert stats["queued_count"] == 2
    assert stats["processed_count"] == 1


def test_dashboard_search_empty():
    state = AppState()

    server_thread = threading.Thread(
        target=run_dashboard_server,
        args=(state, "127.0.0.1", 8012),
        daemon=True,
    )
    server_thread.start()
    time.sleep(0.2)

    status, payload = get_json("http://127.0.0.1:8012/search?q=python")
    assert status == 200
    assert payload["query"] == "python"
    assert payload["count"] == 0
    assert payload["results"] == []


def test_dashboard_rejects_invalid_route():
    state = AppState()

    server_thread = threading.Thread(
        target=run_dashboard_server,
        args=(state, "127.0.0.1", 8013),
        daemon=True,
    )
    server_thread.start()
    time.sleep(0.2)

    try:
        urllib.request.urlopen("http://127.0.0.1:8013/unknown", timeout=3)
        assert False
    except Exception as exc:
        assert "HTTP Error 404" in str(exc)

def test_dashboard_root_page():
    state = AppState()

    server_thread = threading.Thread(
        target=run_dashboard_server,
        args=(state, "127.0.0.1", 8014),
        daemon=True,
    )
    server_thread.start()
    time.sleep(0.2)

    with urllib.request.urlopen("http://127.0.0.1:8014/", timeout=3) as response:
        body = response.read().decode("utf-8")

    assert response.status == 200
    assert "Google in a Day Dashboard" in body
    assert "Start Crawl" in body
    assert "Search" in body