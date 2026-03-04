#!/bin/bash

################################################################################
# Setup Verification Script
# Verifies that all dependencies and tools are properly installed
################################################################################

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║          QA AUTOMATION SYSTEM - SETUP VERIFICATION            ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

cd "$PROJECT_DIR"

CHECKS_PASSED=0
CHECKS_FAILED=0

check_command() {
    local cmd=$1
    local name=$2
    local install_hint=$3
    
    if command -v "$cmd" &> /dev/null; then
        version=$($cmd --version 2>&1 | head -1)
        echo "✅ $name: $version"
        CHECKS_PASSED=$((CHECKS_PASSED + 1))
    else
        echo "❌ $name: Not installed"
        echo "   Install: $install_hint"
        CHECKS_FAILED=$((CHECKS_FAILED + 1))
    fi
}

check_python_package() {
    local package=$1
    
    if python -c "import $package" 2>/dev/null; then
        echo "✅ Python package: $package"
        CHECKS_PASSED=$((CHECKS_PASSED + 1))
    else
        echo "❌ Python package: $package not installed"
        CHECKS_FAILED=$((CHECKS_FAILED + 1))
    fi
}

check_npm_package() {
    local package=$1
    
    if npm list "$package" &>/dev/null || npm list -g "$package" &>/dev/null; then
        echo "✅ npm package: $package"
        CHECKS_PASSED=$((CHECKS_PASSED + 1))
    else
        echo "⚠️  npm package: $package not installed"
        CHECKS_FAILED=$((CHECKS_FAILED + 1))
    fi
}

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Core Requirements"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

check_command "python3" "Python" "brew install python3 or apt-get install python3"
check_command "pip3" "pip" "curl https://bootstrap.pypa.io/get-pip.py | python3"
check_command "node" "Node.js" "brew install node or apt-get install nodejs"
check_command "npm" "npm" "Comes with Node.js"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Testing Tools"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

check_python_package "pytest"
check_python_package "selenium"
check_python_package "requests"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Code Quality Tools"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

check_python_package "pylint"
check_python_package "radon"
check_python_package "black"
check_command "eslint" "ESLint" "npm install -g eslint"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Security Tools"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

check_command "snyk" "Snyk" "npm install -g snyk"
check_python_package "safety"
check_python_package "bandit"
check_command "zap-baseline.py" "OWASP ZAP" "brew install --cask owasp-zap"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Performance Tools"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

check_command "k6" "k6" "brew install k6 or see https://k6.io/docs/getting-started/installation/"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "File Structure"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

check_file() {
    local file=$1
    local description=$2
    
    if [ -f "$file" ] || [ -d "$file" ]; then
        echo "✅ $description: $file"
        CHECKS_PASSED=$((CHECKS_PASSED + 1))
    else
        echo "❌ $description: $file not found"
        CHECKS_FAILED=$((CHECKS_FAILED + 1))
    fi
}

check_file "requirements.txt" "Python dependencies"
check_file "package.json" "Node.js dependencies"
check_file "pytest.ini" "Pytest configuration"
check_file "config/pylint.rc" "Pylint configuration"
check_file "config/eslint.config.js" "ESLint configuration"
check_file "tests/conftest.py" "Pytest fixtures"
check_file "tests/page_objects/base_page.py" "Base page object"
check_file "scripts/run_all_qa.sh" "Master script"
check_file "scripts/generate_dashboard.py" "Dashboard generator"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Environment Configuration"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

if [ -f ".env" ]; then
    echo "✅ .env file exists"
    CHECKS_PASSED=$((CHECKS_PASSED + 1))
else
    echo "⚠️  .env file not found (using defaults)"
    echo "   Create from: cp .env.example .env"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Summary"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Checks Passed: $CHECKS_PASSED"
echo "Checks Failed: $CHECKS_FAILED"
echo ""

if [ $CHECKS_FAILED -eq 0 ]; then
    echo "✅ All checks passed! System is ready."
    echo ""
    echo "Next steps:"
    echo "  1. Run: ./scripts/run_all_qa.sh"
    echo "  2. View: open reports/dashboard/index.html"
    exit 0
else
    echo "⚠️  Some checks failed. Please install missing dependencies."
    echo ""
    echo "Quick install:"
    echo "  pip install -r requirements.txt"
    echo "  npm install"
    exit 1
fi
