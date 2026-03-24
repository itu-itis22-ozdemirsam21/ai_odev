# Google in a Day

A student project that implements a simple concurrent web crawler and real-time search engine using mostly Python standard library components.

## Features

- Recursive crawling from an origin URL up to a maximum depth
- Visited set to avoid duplicate crawling
- Bounded queue with basic back-pressure/throttling behavior
- Concurrent crawling with worker threads
- Live in-memory indexing with automatic persistence to disk (.data files)
- Search ranking based on an exact mathematical formula: score = (frequency * 10) + 1000 - (depth * 5)
- Real-time dashboard for crawl progress and search

## Architecture Overview

The system is organized into the following modules:

- `crawler.py`: fetches pages, manages the crawl queue, workers, and crawl flow
- `parser_utils.py`: URL normalization, link extraction, title/text extraction
- `indexer.py`: transforms fetched HTML into `CrawledPage` objects
- `search.py`: tokenization, indexing, and query handling
- `storage.py`: flat file persistence layer writing to `data/storage/*.data` files
- `state.py`: thread-safe shared state handling memory index and disk loading
- `dashboard.py`: HTTP server and simple browser-based dashboard
- `main.py`: application entry point

## Concurrency Design

The crawler uses:
- a bounded `Queue`
- multiple worker threads
- thread-safe shared state using locks

This allows indexing and searching to happen concurrently without corrupting shared data.

## Back Pressure Strategy

A bounded queue is used to prevent unbounded growth in pending crawl work. If the queue is full, new URLs are dropped and the throttling status is updated. This is a simple but explainable back-pressure mechanism suitable for a student project.

## Search Design

Pages are indexed in memory.
The ranking heuristic uses a precise assigned formula:
- `score = (frequency * 10) + 1000 - (depth * 5)`
- `frequency` is calculated from the occurrences of the search token on the page.

Each result returns:
- `relevant_url`
- `origin_url`
- `depth`
- `frequency`

## Dashboard

The dashboard provides:
- crawl start form
- current indexing stats
- queue depth
- throttling status
- live search over the current in-memory index

## How to Run

### 1. Install Python
Use Python 3.8+.

### 2. Install test dependency
```bash
pip install pytest