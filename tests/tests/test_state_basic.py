from app.state import AppState


def test_add_visited_only_once():
    state = AppState()

    assert state.add_visited("https://example.com") is True
    assert state.add_visited("https://example.com") is False
    assert state.visited_count() == 1


def test_stats_update_correctly():
    state = AppState()

    state.increment_queued(5)
    state.decrease_queue_depth(2)
    state.increment_processed(2)
    state.increment_indexed(1)
    state.increment_dropped(1)
    state.set_throttled(True)

    stats = state.get_stats()

    assert stats.queued_count == 5
    assert stats.queue_depth == 3
    assert stats.processed_count == 2
    assert stats.indexed_count == 1
    assert stats.dropped_count == 1
    assert stats.throttled is True


def test_search_aggregates_scores():
    state = AppState()

    state.add_index_entry(
        token="python",
        relevant_url="https://example.com/a",
        origin_url="https://example.com",
        depth=1,
        score=2,
    )
    state.add_index_entry(
        token="search",
        relevant_url="https://example.com/a",
        origin_url="https://example.com",
        depth=1,
        score=4,
    )
    state.add_index_entry(
        token="python",
        relevant_url="https://example.com/b",
        origin_url="https://example.com",
        depth=1,
        score=1,
    )

    results = state.search(["python", "search"])

    assert len(results) == 2
    assert results[0].relevant_url == "https://example.com/a"
    assert results[0].score == 6
    assert results[1].relevant_url == "https://example.com/b"
    assert results[1].score == 1