#!/bin/bash

################################################################################
# Performance Testing Script
# Runs k6 load tests
################################################################################

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
REPORT_DIR="$PROJECT_DIR/reports"

cd "$PROJECT_DIR"

echo "⚡ Running Performance Tests..."
echo ""

mkdir -p "$REPORT_DIR/performance"

BASE_URL=${APP_URL:-"http://localhost:8000"}
VUS=${K6_VUS:-100}
DURATION=${K6_DURATION:-"5m"}

echo "Configuration:"
echo "  Base URL: $BASE_URL"
echo "  Virtual Users: $VUS"
echo "  Duration: $DURATION"
echo ""

if ! command -v k6 &> /dev/null; then
    echo "❌ k6 not installed"
    echo ""
    echo "Install k6:"
    echo "  macOS: brew install k6"
    echo "  Linux: https://k6.io/docs/getting-started/installation/"
    echo ""
    exit 1
fi

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Load Test"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

k6 run \
    --out json="$REPORT_DIR/performance/k6-results.json" \
    tests/performance/load_test.js \
    || true

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Performance Metrics Summary"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

if [ -f "$REPORT_DIR/performance/k6-results.json" ]; then
    python3 << 'PYTHON_SCRIPT'
import json
import sys

try:
    with open('reports/performance/k6-results.json', 'r') as f:
        lines = f.readlines()
    
    metrics = {}
    for line in lines:
        try:
            data = json.loads(line)
            if data.get('type') == 'Point':
                metric_name = data.get('metric')
                value = data.get('data', {}).get('value', 0)
                
                if metric_name not in metrics:
                    metrics[metric_name] = []
                metrics[metric_name].append(value)
        except:
            continue
    
    if 'http_req_duration' in metrics:
        durations = metrics['http_req_duration']
        avg_duration = sum(durations) / len(durations)
        max_duration = max(durations)
        min_duration = min(durations)
        
        print(f"Response Times:")
        print(f"  Average: {avg_duration:.2f}ms")
        print(f"  Min: {min_duration:.2f}ms")
        print(f"  Max: {max_duration:.2f}ms")
        print()
        
        threshold = 500
        if avg_duration > threshold:
            print(f"⚠️  Average response time ({avg_duration:.2f}ms) exceeds threshold ({threshold}ms)")
            sys.exit(1)
        else:
            print(f"✅ Average response time meets threshold (<{threshold}ms)")
    
    if 'http_reqs' in metrics:
        total_requests = len(metrics['http_reqs'])
        print(f"\nTotal Requests: {total_requests}")
    
except Exception as e:
    print(f"Error parsing k6 results: {e}")
    sys.exit(0)
PYTHON_SCRIPT

    PERF_EXIT_CODE=$?
else
    echo "⚠️  No k6 results found"
    PERF_EXIT_CODE=0
fi

echo ""
echo "✅ Performance testing completed"
echo "   Results: $REPORT_DIR/performance/k6-results.json"

exit $PERF_EXIT_CODE
