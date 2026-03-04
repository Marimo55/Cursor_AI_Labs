#!/bin/bash

################################################################################
# Code Quality Checks Script
# Runs linting and complexity analysis
################################################################################

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
REPORT_DIR="$PROJECT_DIR/reports"

cd "$PROJECT_DIR"

echo "🔍 Running Code Quality Checks..."
echo ""

mkdir -p "$REPORT_DIR"

QUALITY_PASSED=true

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Python Code Quality (Pylint)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

if [ -d "src" ]; then
    pylint src/ \
        --rcfile=config/pylint.rc \
        --output-format=json \
        > "$REPORT_DIR/pylint-report.json" \
        || true
    
    pylint src/ \
        --rcfile=config/pylint.rc \
        --output-format=text \
        > "$REPORT_DIR/pylint-report.txt" \
        || true
    
    if [ -f "$REPORT_DIR/pylint-report.txt" ]; then
        PYLINT_SCORE=$(grep "Your code has been rated" "$REPORT_DIR/pylint-report.txt" | grep -oP '\d+\.\d+' | head -1 || echo "0")
        echo "Pylint Score: $PYLINT_SCORE/10.0"
        
        THRESHOLD=${PYLINT_THRESHOLD:-8.0}
        if (( $(echo "$PYLINT_SCORE < $THRESHOLD" | bc -l) )); then
            echo "⚠️  Pylint score below threshold ($THRESHOLD)"
            QUALITY_PASSED=false
        else
            echo "✅ Pylint score meets threshold"
        fi
    fi
else
    echo "⚠️  No src directory found, skipping Python linting"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Python Complexity Analysis (Radon)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

if [ -d "src" ]; then
    radon cc src/ -a -s -j > "$REPORT_DIR/complexity.json" || true
    radon cc src/ -a -s || true
    
    HIGH_COMPLEXITY=$(radon cc src/ -n C -s 2>/dev/null | wc -l)
    if [ "$HIGH_COMPLEXITY" -gt 0 ]; then
        echo "⚠️  Found $HIGH_COMPLEXITY functions with high complexity (>10)"
        QUALITY_PASSED=false
    else
        echo "✅ All functions have acceptable complexity"
    fi
else
    echo "⚠️  No src directory found, skipping complexity analysis"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "JavaScript Code Quality (ESLint)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

if [ -f "package.json" ] && [ -d "src" ]; then
    npm run lint:json || true
    
    if [ -f "$REPORT_DIR/eslint-report.json" ]; then
        ESLINT_ERRORS=$(python -c "import json; data=json.load(open('$REPORT_DIR/eslint-report.json')); print(sum(f['errorCount'] for f in data))" 2>/dev/null || echo "0")
        ESLINT_WARNINGS=$(python -c "import json; data=json.load(open('$REPORT_DIR/eslint-report.json')); print(sum(f['warningCount'] for f in data))" 2>/dev/null || echo "0")
        
        echo "ESLint Errors: $ESLINT_ERRORS"
        echo "ESLint Warnings: $ESLINT_WARNINGS"
        
        if [ "$ESLINT_ERRORS" -gt 0 ]; then
            echo "⚠️  ESLint found errors"
            QUALITY_PASSED=false
        else
            echo "✅ No ESLint errors"
        fi
    fi
else
    echo "⚠️  No JavaScript files found, skipping ESLint"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Code Formatting Check (Black)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

if [ -d "src" ]; then
    black --check src/ tests/ || true
    echo "✅ Code formatting checked"
else
    echo "⚠️  No src directory found, skipping formatting check"
fi

echo ""
if [ "$QUALITY_PASSED" = true ]; then
    echo "✅ Code quality checks passed"
    exit 0
else
    echo "⚠️  Some quality checks failed (non-blocking)"
    exit 0
fi
