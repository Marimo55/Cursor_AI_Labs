#!/bin/bash

################################################################################
# Master QA Automation Script
# Runs all QA checks: tests, code quality, security, performance
################################################################################

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
REPORT_DIR="$PROJECT_DIR/reports"
TIMESTAMP=$(date +"%Y-%m-%d_%H-%M-%S")
RUN_DIR="$REPORT_DIR/$TIMESTAMP"

source "$PROJECT_DIR/.env" 2>/dev/null || true

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║           QA AUTOMATION SUITE - MASTER EXECUTION               ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "Timestamp: $TIMESTAMP"
echo "Project: $PROJECT_DIR"
echo "Reports: $RUN_DIR"
echo ""

mkdir -p "$RUN_DIR"
mkdir -p "$REPORT_DIR/logs"

LOG_FILE="$REPORT_DIR/logs/qa-run-$TIMESTAMP.log"
exec > >(tee -a "$LOG_FILE") 2>&1

TOTAL_CHECKS=5
CURRENT_CHECK=0
FAILED_CHECKS=0

run_check() {
    local check_name=$1
    local check_script=$2
    
    CURRENT_CHECK=$((CURRENT_CHECK + 1))
    
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "[$CURRENT_CHECK/$TOTAL_CHECKS] Running: $check_name"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    
    if bash "$check_script"; then
        echo "✅ $check_name: PASSED"
    else
        echo "❌ $check_name: FAILED"
        FAILED_CHECKS=$((FAILED_CHECKS + 1))
    fi
}

cd "$PROJECT_DIR"

echo "📦 Installing dependencies..."
if [ -f "requirements.txt" ]; then
    pip install -q -r requirements.txt
fi

if [ -f "package.json" ]; then
    npm install --silent
fi

run_check "Test Automation" "$SCRIPT_DIR/run_tests.sh"

run_check "Code Quality Checks" "$SCRIPT_DIR/run_quality_checks.sh"

run_check "Security Scanning" "$SCRIPT_DIR/run_security_scan.sh"

run_check "Performance Testing" "$SCRIPT_DIR/run_performance.sh"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Generating Quality Dashboard..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

python "$SCRIPT_DIR/generate_dashboard.py"

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                     EXECUTION SUMMARY                          ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "Total Checks: $TOTAL_CHECKS"
echo "Passed: $((TOTAL_CHECKS - FAILED_CHECKS))"
echo "Failed: $FAILED_CHECKS"
echo ""
echo "Reports Location: $RUN_DIR"
echo "Dashboard: $REPORT_DIR/dashboard/index.html"
echo "Log File: $LOG_FILE"
echo ""

if [ $FAILED_CHECKS -eq 0 ]; then
    echo "✅ All QA checks passed!"
    echo ""
    echo "View dashboard:"
    echo "  open $REPORT_DIR/dashboard/index.html"
    exit 0
else
    echo "❌ $FAILED_CHECKS check(s) failed!"
    echo ""
    echo "Review logs for details:"
    echo "  cat $LOG_FILE"
    exit 1
fi
