"""Run before/after performance benchmarks for Blog API caching."""
import argparse
import json
import os
import signal
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed


def request_json(method, url, payload=None, headers=None, timeout=10):
    body = None
    all_headers = {'Content-Type': 'application/json'}
    if headers:
        all_headers.update(headers)
    if payload is not None:
        body = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(url=url, data=body, headers=all_headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        data = response.read()
        text = data.decode('utf-8') if data else ''
        parsed = json.loads(text) if text else None
        return response.status, parsed


def wait_for_server(base_url, timeout_sec=25):
    start = time.perf_counter()
    while time.perf_counter() - start < timeout_sec:
        try:
            with urllib.request.urlopen(f'{base_url}/api/docs', timeout=1.5) as response:
                if response.status == 200:
                    return True
        except Exception:
            time.sleep(0.25)
    return False


def start_server(port, cache_enabled):
    env = os.environ.copy()
    env['FLASK_ENV'] = 'development'
    env['CACHE_ENABLED'] = '1' if cache_enabled else '0'
    cmd = [
        sys.executable, '-m', 'flask',
        '--app', 'run:app',
        'run',
        '--no-debugger',
        '--no-reload',
        '--port', str(port),
    ]
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        env=env,
    )
    return proc


def stop_server(proc):
    if proc.poll() is not None:
        return
    proc.send_signal(signal.SIGTERM)
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=5)


def p95(latencies_ms):
    if not latencies_ms:
        return 0.0
    sorted_data = sorted(latencies_ms)
    idx = max(0, int(0.95 * len(sorted_data)) - 1)
    return sorted_data[idx]


def run_load_test(url, method='GET', headers=None, payload=None, total_requests=200, concurrency=25):
    latencies_ms = []
    errors = 0
    started = time.perf_counter()

    def one_call():
        t0 = time.perf_counter()
        try:
            request_json(method, url, payload=payload, headers=headers, timeout=10)
            return (time.perf_counter() - t0) * 1000.0, None
        except urllib.error.HTTPError as exc:
            return (time.perf_counter() - t0) * 1000.0, f'HTTP {exc.code}'
        except Exception as exc:  # noqa: BLE001
            return (time.perf_counter() - t0) * 1000.0, str(exc)

    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        futures = [pool.submit(one_call) for _ in range(total_requests)]
        for future in as_completed(futures):
            latency_ms, error = future.result()
            latencies_ms.append(latency_ms)
            if error is not None:
                errors += 1

    elapsed = time.perf_counter() - started
    success = total_requests - errors
    return {
        'total_requests': total_requests,
        'success_requests': success,
        'errors': errors,
        'duration_sec': elapsed,
        'rps': success / elapsed if elapsed > 0 else 0.0,
        'avg_ms': statistics.mean(latencies_ms) if latencies_ms else 0.0,
        'median_ms': statistics.median(latencies_ms) if latencies_ms else 0.0,
        'p95_ms': p95(latencies_ms),
    }


def prepare_test_data(base_url, posts_count=200):
    suffix = int(time.time() * 1000)
    username = f'bench_user_{suffix}'
    email = f'bench_{suffix}@example.com'
    status, payload = request_json('POST', f'{base_url}/api/auth/register', {
        'username': username,
        'email': email,
        'password': 'secret123',
    })
    if status != 201:
        raise RuntimeError(f'Failed to register benchmark user: {payload}')
    token = payload['access_token']
    headers = {'Authorization': f'Bearer {token}'}

    created_post_ids = []
    for i in range(posts_count):
        title = f'Bench Post {i} {suffix}'
        status, post_payload = request_json('POST', f'{base_url}/api/posts', {
            'title': title,
            'content': f'Payload for {title}',
            'published': True,
        }, headers=headers)
        if status != 201:
            raise RuntimeError(f'Failed to create benchmark post: {post_payload}')
        created_post_ids.append(post_payload['id'])
    return created_post_ids


def run_scenario(port, cache_enabled, total_requests, concurrency, posts_count):
    proc = start_server(port=port, cache_enabled=cache_enabled)
    base_url = f'http://127.0.0.1:{port}'
    try:
        if not wait_for_server(base_url):
            raise RuntimeError(f'Server failed to start on port {port}')

        post_ids = prepare_test_data(base_url, posts_count=posts_count)
        hot_post_id = post_ids[-1]
        # Warm cache before measurements when enabled.
        request_json('GET', f'{base_url}/api/posts?page=1')
        request_json('GET', f'{base_url}/api/posts/{hot_post_id}')

        list_metrics = run_load_test(
            url=f'{base_url}/api/posts?page=1',
            total_requests=total_requests,
            concurrency=concurrency,
        )
        detail_metrics = run_load_test(
            url=f'{base_url}/api/posts/{hot_post_id}',
            total_requests=total_requests,
            concurrency=concurrency,
        )
        return {
            'cache_enabled': cache_enabled,
            'list': list_metrics,
            'detail': detail_metrics,
        }
    finally:
        stop_server(proc)


def pct_improvement(before, after):
    if before == 0:
        return 0.0
    return ((before - after) / before) * 100.0


def pct_gain(before, after):
    if before == 0:
        return 0.0
    return ((after - before) / before) * 100.0


def build_report(baseline, cached):
    list_latency_gain = pct_improvement(baseline['list']['avg_ms'], cached['list']['avg_ms'])
    detail_latency_gain = pct_improvement(baseline['detail']['avg_ms'], cached['detail']['avg_ms'])
    list_rps_gain = pct_gain(baseline['list']['rps'], cached['list']['rps'])
    detail_rps_gain = pct_gain(baseline['detail']['rps'], cached['detail']['rps'])

    lines = [
        '# Blog API Performance Benchmark Report',
        '',
        '## Setup',
        f"- Baseline: `CACHE_ENABLED=0`",
        f"- Optimized: `CACHE_ENABLED=1`",
        '',
        '## Results (List Endpoint: `GET /api/posts?page=1`)',
        f"- Baseline avg latency: `{baseline['list']['avg_ms']:.2f} ms`",
        f"- Cached avg latency: `{cached['list']['avg_ms']:.2f} ms`",
        f"- Latency improvement: `{list_latency_gain:.2f}%`",
        f"- Baseline throughput: `{baseline['list']['rps']:.2f} req/s`",
        f"- Cached throughput: `{cached['list']['rps']:.2f} req/s`",
        f"- Throughput gain: `{list_rps_gain:.2f}%`",
        '',
        '## Results (Detail Endpoint: `GET /api/posts/<id>`)',
        f"- Baseline avg latency: `{baseline['detail']['avg_ms']:.2f} ms`",
        f"- Cached avg latency: `{cached['detail']['avg_ms']:.2f} ms`",
        f"- Latency improvement: `{detail_latency_gain:.2f}%`",
        f"- Baseline throughput: `{baseline['detail']['rps']:.2f} req/s`",
        f"- Cached throughput: `{cached['detail']['rps']:.2f} req/s`",
        f"- Throughput gain: `{detail_rps_gain:.2f}%`",
        '',
        '## Goal Check',
        f"- Reduce response time by 50%: {'PASS' if max(list_latency_gain, detail_latency_gain) >= 50 else 'FAIL'}",
        f"- Handle 3x more concurrent requests (>=200% throughput gain): {'PASS' if max(list_rps_gain, detail_rps_gain) >= 200 else 'FAIL'}",
    ]
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description='Benchmark Blog API cache performance.')
    parser.add_argument('--port-baseline', type=int, default=5012)
    parser.add_argument('--port-cached', type=int, default=5013)
    parser.add_argument('--requests', type=int, default=200)
    parser.add_argument('--concurrency', type=int, default=25)
    parser.add_argument('--posts', type=int, default=200)
    parser.add_argument(
        '--output',
        default='performance_report.md',
        help='Markdown report output path (default: performance_report.md)',
    )
    args = parser.parse_args()

    baseline = run_scenario(
        port=args.port_baseline,
        cache_enabled=False,
        total_requests=args.requests,
        concurrency=args.concurrency,
        posts_count=args.posts,
    )
    cached = run_scenario(
        port=args.port_cached,
        cache_enabled=True,
        total_requests=args.requests,
        concurrency=args.concurrency,
        posts_count=args.posts,
    )

    report = build_report(baseline, cached)
    with open(args.output, 'w', encoding='utf-8') as file:
        file.write(report + '\n')

    print(report)
    print(f'\nSaved report to: {args.output}')


if __name__ == '__main__':
    main()
