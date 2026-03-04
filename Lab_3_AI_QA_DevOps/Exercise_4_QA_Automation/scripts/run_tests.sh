#!/bin/bash

################################################################################
# Test Automation Script
# Runs all automated tests with coverage reporting
################################################################################

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
REPORT_DIR="$PROJECT_DIR/reports"

cd "$PROJECT_DIR"

echo "🧪 Running Test Suite..."
echo ""

mkdir -p "$REPORT_DIR"
mkdir -p "$REPORT_DIR/coverage"
mkdir -p "$REPORT_DIR/screenshots"
mkdir -p logs

export PYTHONPATH="$PROJECT_DIR:$PYTHONPATH"

echo "Running pytest with coverage..."
pytest tests/ \
    --cov=src \
    --cov-report=html:reports/coverage \
    --cov-report=json:reports/coverage.json \
    --cov-report=term-missing \
    --html=reports/pytest-report.html \
    --self-contained-html \
    --json-report \
    --json-report-file=reports/test-report.json \
    -v \
    || true

if [ -f "reports/coverage.json" ]; then
    COVERAGE=$(python -c "import json; data=json.load(open('reports/coverage.json')); print(f\"{data['totals']['percent_covered']:.2f}\")")
    echo ""
    echo "📊 Test Coverage: $COVERAGE%"
    
    THRESHOLD=${COVERAGE_THRESHOLD:-80}
    if (( $(echo "$COVERAGE < $THRESHOLD" | bc -l) )); then
        echo "⚠️  Coverage below threshold ($THRESHOLD%)"
    else
        echo "✅ Coverage meets threshold ($THRESHOLD%)"
    fi
fi

if [ -f "reports/test-report.json" ]; then
    TOTAL=$(python -c "import json; data=json.load(open('reports/test-report.json')); print(data['summary']['total'])")
    PASSED=$(python -c "import json; data=json.load(open('reports/test-report.json')); print(data['summary'].get('passed', 0))")
    FAILED=$(python -c "import json; data=json.load(open('reports/test-report.json')); print(data['summary'].get('failed', 0))")
    
    echo ""
    echo "📋 Test Results:"
    echo "   Total:  $TOTAL"
    echo "   Passed: $PASSED"
    echo "   Failed: $FAILED"
fi

echo ""
echo "✅ Test execution completed"
echo "   Report: reports/pytest-report.html"
echo "   Coverage: reports/coverage/index.html"

exit 0
