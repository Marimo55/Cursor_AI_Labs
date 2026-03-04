# Blog API Performance Benchmark Report

## Setup
- Baseline: `CACHE_ENABLED=0`
- Optimized: `CACHE_ENABLED=1`

## Results (List Endpoint: `GET /api/posts?page=1`)
- Baseline avg latency: `55.26 ms`
- Cached avg latency: `6.45 ms`
- Latency improvement: `88.34%`
- Baseline throughput: `344.60 req/s`
- Cached throughput: `2774.98 req/s`
- Throughput gain: `705.29%`

## Results (Detail Endpoint: `GET /api/posts/<id>`)
- Baseline avg latency: `22.26 ms`
- Cached avg latency: `6.01 ms`
- Latency improvement: `73.01%`
- Baseline throughput: `835.71 req/s`
- Cached throughput: `3000.05 req/s`
- Throughput gain: `258.98%`

## Goal Check
- Reduce response time by 50%: PASS
- Handle 3x more concurrent requests (>=200% throughput gain): PASS
