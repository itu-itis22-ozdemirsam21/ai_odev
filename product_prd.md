# Product PRD

## Project Title
Google in a Day

## Problem Statement

Search engines rely on crawling, indexing, and query processing across continuously discovered web pages. This project aims to implement a simplified version of that pipeline as a teaching exercise using AI-assisted software development and explainable system design.

## Goals

- Build a functional recursive web crawler
- Support crawling from an origin URL up to a maximum depth
- Prevent duplicate crawling with a visited set
- Index page content while crawling is still active
- Persist indexed content to disk to prevent data loss across restarts
- Allow live search during indexing
- Expose crawl state through a real-time dashboard
- Demonstrate concurrency handling and back-pressure

## Non-Goals

- Building a production-grade internet-scale search engine
- Advanced ranking models
- Full browser rendering or JavaScript execution
- Distributed crawling
- Full compliance systems such as robots.txt or sophisticated politeness policies

## Core Features

1. Recursive crawling from a seed/origin URL
2. Max depth control
3. Duplicate prevention using a visited set
4. HTML fetch and lightweight parsing
5. Text extraction and indexing
6. Query engine returning `(relevant_url, origin_url, depth)`
7. Real-time dashboard
8. Back-pressure via bounded queue
9. Concurrent worker-based crawling

## Technical Requirements

### Indexer
- Start from an origin URL
- Crawl recursively up to depth `k`
- Ensure no page is crawled twice
- Prefer native or standard-library-based implementation

### Searcher
- Return a list of triples: `(relevant_url, origin_url, depth)`
- Support searching while indexing continues
- Use thread-safe shared state
- Use a simple relevancy heuristic

## Concurrency Requirements

- Multiple worker threads must safely process crawl tasks
- Shared state must be synchronized
- Searching must be safe during concurrent indexing
- No data corruption should occur

## Back-Pressure Requirements

- The crawl queue must be bounded
- Queue depth must be visible
- The system must indicate throttling/back-pressure status
- The queue should not grow without limit

## Search Ranking Heuristic

A lightweight ranking model is used based on the assignment requirements:
- Result scores are calculated using the exact formula: `score = (frequency * 10) + 1000 - (depth * 5)`

## UI / Dashboard Requirements

The dashboard must show:
- crawl start controls
- processed URLs
- queued URLs
- queue depth
- throttling status
- live search interface

## Acceptance Criteria

The project is successful if:
- crawling works recursively up to a max depth
- duplicate URLs are not crawled twice
- search works while crawl is active
- queue depth and throttling are visible
- thread-safe structures prevent corruption
- dashboard is functional
- tests pass

## Risks and Assumptions

### Risks
- Lightweight parsing may miss some links
- Some sites may block requests
- In-memory processing limits the scale of crawl queues 

### Assumptions
- The project is intended for student-scale workloads
- Native/standard library tools are preferred over large frameworks
- Simplicity and explainability are more important than production-grade completeness