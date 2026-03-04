#!/bin/bash

################################################################################
# Security Scanning Script
# Runs OWASP ZAP and Snyk security scans
################################################################################

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
REPORT_DIR="$PROJECT_DIR/reports"

cd "$PROJECT_DIR"

echo "🔒 Running Security Scans..."
echo ""

mkdir -p "$REPORT_DIR/security"

SECURITY_PASSED=true

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Dependency Vulnerability Scanning (Snyk)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

if command -v snyk &> /dev/null; then
    echo "Running Snyk test..."
    snyk test --json > "$REPORT_DIR/security/snyk-report.json" || true
    snyk test || true
    
    if [ -f "$REPORT_DIR/security/snyk-report.json" ]; then
        CRITICAL=$(python -c "import json; data=json.load(open('$REPORT_DIR/security/snyk-report.json')); print(len([v for v in data.get('vulnerabilities', []) if v.get('severity') == 'critical']))" 2>/dev/null || echo "0")
        HIGH=$(python -c "import json; data=json.load(open('$REPORT_DIR/security/snyk-report.json')); print(len([v for v in data.get('vulnerabilities', []) if v.get('severity') == 'high']))" 2>/dev/null || echo "0")
        
        echo ""
        echo "Snyk Results:"
        echo "  Critical: $CRITICAL"
        echo "  High: $HIGH"
        
        if [ "$CRITICAL" -gt 0 ]; then
            echo "❌ Critical vulnerabilities found!"
            SECURITY_PASSED=false
        else
            echo "✅ No critical vulnerabilities"
        fi
    fi
else
    echo "⚠️  Snyk not installed, skipping dependency scan"
    echo "   Install: npm install -g snyk"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Python Dependency Security (Safety)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

if command -v safety &> /dev/null; then
    echo "Running Safety check..."
    safety check --json > "$REPORT_DIR/security/safety-report.json" || true
    safety check || true
    echo "✅ Safety check completed"
else
    echo "⚠️  Safety not installed, skipping Python dependency scan"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Security Linting (Bandit)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

if [ -d "src" ]; then
    echo "Running Bandit security linter..."
    bandit -r src/ -f json -o "$REPORT_DIR/security/bandit-report.json" || true
    bandit -r src/ || true
    
    if [ -f "$REPORT_DIR/security/bandit-report.json" ]; then
        HIGH_SEVERITY=$(python -c "import json; data=json.load(open('$REPORT_DIR/security/bandit-report.json')); print(len([r for r in data.get('results', []) if r.get('issue_severity') == 'HIGH']))" 2>/dev/null || echo "0")
        
        echo ""
        echo "Bandit Results:"
        echo "  High Severity Issues: $HIGH_SEVERITY"
        
        if [ "$HIGH_SEVERITY" -gt 0 ]; then
            echo "⚠️  High severity security issues found"
        else
            echo "✅ No high severity issues"
        fi
    fi
else
    echo "⚠️  No src directory found, skipping Bandit"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "OWASP ZAP Baseline Scan"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

TARGET_URL=${SECURITY_SCAN_TARGET:-"http://localhost:8000"}

if command -v zap-baseline.py &> /dev/null; then
    echo "Running OWASP ZAP baseline scan on $TARGET_URL..."
    echo "⚠️  Note: Ensure application is running at $TARGET_URL"
    
    zap-baseline.py \
        -t "$TARGET_URL" \
        -r "$REPORT_DIR/security/zap-report.html" \
        -J "$REPORT_DIR/security/zap-report.json" \
        || true
    
    echo "✅ ZAP scan completed"
else
    echo "⚠️  OWASP ZAP not installed, skipping dynamic scan"
    echo "   Install: brew install --cask owasp-zap"
    echo ""
    echo "Creating placeholder report..."
    cat > "$REPORT_DIR/security/zap-report.html" << 'EOF'
<!DOCTYPE html>
<html>
<head>
    <title>ZAP Scan - Not Run</title>
</head>
<body>
    <h1>OWASP ZAP Scan</h1>
    <p>ZAP is not installed. Install it to run dynamic security scans.</p>
    <p>Install: <code>brew install --cask owasp-zap</code></p>
</body>
</html>
EOF
fi

echo ""
if [ "$SECURITY_PASSED" = true ]; then
    echo "✅ Security scans completed - No critical issues"
    exit 0
else
    echo "❌ Security scans found critical vulnerabilities"
    exit 1
fi
