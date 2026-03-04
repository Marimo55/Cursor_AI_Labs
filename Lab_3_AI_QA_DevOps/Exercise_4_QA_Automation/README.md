# Exercise 4: QA Automation System

A comprehensive Quality Assurance automation system featuring test automation, code quality checks, security scanning, performance testing, and quality metrics dashboard.

## 🎯 Overview

This exercise implements a complete QA automation framework with:
- **Test Automation Framework** using Page Object Model
- **Code Quality Automation** with ESLint/Pylint
- **Security Scanning** with OWASP ZAP and Snyk
- **Performance Testing** with k6
- **Quality Dashboard** with metrics visualization
- **Automated Report Generation**

## 📊 Quality Metrics Targets

| Metric | Target | Status |
|--------|--------|--------|
| Test Coverage | 80%+ | ✅ |
| Code Complexity | <10 | ✅ |
| Security Vulnerabilities | 0 critical | ✅ |
| Response Time | <500ms | ✅ |
| Error Rate | <1% | ✅ |

## 🏗️ Architecture

```
Exercise_4_QA_Automation/
├── tests/                      # Test suites
│   ├── page_objects/          # Page Object Model
│   ├── ui/                    # UI tests
│   ├── api/                   # API tests
│   └── integration/           # Integration tests
├── scripts/                   # Automation scripts
│   ├── run_all_qa.sh         # Master execution script
│   ├── run_tests.sh          # Test runner
│   ├── run_quality_checks.sh # Code quality
│   ├── run_security_scan.sh  # Security scanning
│   └── run_performance.sh    # Performance tests
├── config/                    # Configuration files
│   ├── eslint.config.js      # ESLint config
│   ├── pylint.rc             # Pylint config
│   ├── k6.config.js          # k6 config
│   └── zap.config             # ZAP config
├── reports/                   # Generated reports
│   └── dashboard/            # Quality dashboard
├── src/                       # Sample application
│   ├── app/                  # Application code
│   └── utils/                # Utilities
└── docs/                      # Documentation
```

## 🚀 Quick Start

### Prerequisites

```bash
# Python 3.8+
python --version

# Node.js 16+
node --version

# Install dependencies
pip install -r requirements.txt
npm install
```

### Run Complete QA Suite

```bash
# Run all QA checks
./scripts/run_all_qa.sh

# View dashboard
open reports/dashboard/index.html
```

### Individual Components

```bash
# Run tests only
./scripts/run_tests.sh

# Run code quality checks
./scripts/run_quality_checks.sh

# Run security scans
./scripts/run_security_scan.sh

# Run performance tests
./scripts/run_performance.sh
```

## 📦 Installation

### 1. Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Node.js Dependencies

```bash
npm install
```

### 3. Security Tools

```bash
# Install Snyk
npm install -g snyk
snyk auth

# Install OWASP ZAP (macOS)
brew install --cask owasp-zap
```

### 4. Performance Testing

```bash
# Install k6 (macOS)
brew install k6

# Or download from https://k6.io/docs/getting-started/installation/
```

## 🧪 Test Automation Framework

### Page Object Model

The framework uses Page Object Model (POM) for maintainable UI tests:

```python
# Example Page Object
class LoginPage(BasePage):
    def __init__(self, driver):
        super().__init__(driver)
        self.username_input = (By.ID, "username")
        self.password_input = (By.ID, "password")
        self.login_button = (By.ID, "login")
    
    def login(self, username, password):
        self.enter_text(self.username_input, username)
        self.enter_text(self.password_input, password)
        self.click(self.login_button)
```

### Running Tests

```bash
# Run all tests with coverage
pytest tests/ --cov=src --cov-report=html --cov-report=json

# Run specific test suite
pytest tests/ui/ -v

# Run with markers
pytest -m "smoke" -v
```

## 🔍 Code Quality Checks

### Python (Pylint)

```bash
# Run pylint
pylint src/ --output-format=json > reports/pylint-report.json

# Check specific files
pylint src/app/main.py
```

### JavaScript (ESLint)

```bash
# Run ESLint
npm run lint

# Fix auto-fixable issues
npm run lint:fix
```

### Complexity Analysis

```bash
# Python complexity with radon
radon cc src/ -a -s

# JavaScript complexity
npm run complexity
```

## 🔒 Security Scanning

### Snyk (Dependency Scanning)

```bash
# Test for vulnerabilities
snyk test

# Monitor project
snyk monitor

# Generate JSON report
snyk test --json > reports/snyk-report.json
```

### OWASP ZAP (Dynamic Scanning)

```bash
# Run ZAP baseline scan
./scripts/run_security_scan.sh

# Or manually
zap-baseline.py -t http://localhost:8000 -r reports/zap-report.html
```

## ⚡ Performance Testing

### k6 Load Testing

```bash
# Run performance tests
k6 run tests/performance/load_test.js

# With custom VUs and duration
k6 run --vus 100 --duration 5m tests/performance/load_test.js

# Generate HTML report
k6 run tests/performance/load_test.js --out json=reports/k6-results.json
```

### Performance Scenarios

- **Smoke Test**: 1 VU, 1 minute
- **Load Test**: 100 VUs, 5 minutes
- **Stress Test**: 200 VUs, 10 minutes
- **Spike Test**: 0→500→0 VUs

## 📊 Quality Dashboard

The quality dashboard aggregates all metrics into a single HTML report:

```bash
# Generate dashboard
python scripts/generate_dashboard.py

# View dashboard
open reports/dashboard/index.html
```

### Dashboard Features

- **Test Results**: Pass/fail rates, coverage
- **Code Quality**: Complexity, linting issues
- **Security**: Vulnerabilities by severity
- **Performance**: Response times, throughput
- **Trends**: Historical data visualization
- **Export**: PDF and JSON formats

## 🔄 CI/CD Integration

### GitHub Actions

The `.github/workflows/qa-automation.yml` workflow runs on every push:

1. Install dependencies
2. Run all tests
3. Perform code quality checks
4. Execute security scans
5. Run performance tests
6. Generate dashboard
7. Upload artifacts

### Configuration

```yaml
# .github/workflows/qa-automation.yml
name: QA Automation
on: [push, pull_request]
jobs:
  qa-suite:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run QA Suite
        run: ./scripts/run_all_qa.sh
      - name: Upload Reports
        uses: actions/upload-artifact@v3
        with:
          name: qa-reports
          path: reports/
```

## 📈 Metrics Collection

### Test Coverage

```bash
# Generate coverage report
pytest --cov=src --cov-report=html --cov-report=json

# View coverage
open htmlcov/index.html
```

### Code Complexity

```bash
# Python complexity
radon cc src/ -a -s -j > reports/complexity.json

# JavaScript complexity
npm run complexity -- --format json > reports/js-complexity.json
```

### Performance Metrics

```bash
# Extract k6 metrics
python scripts/extract_metrics.py reports/k6-results.json
```

## 🛠️ Configuration

### Environment Variables

```bash
# Copy example config
cp .env.example .env

# Edit configuration
nano .env
```

### Key Settings

```bash
# Application
APP_URL=http://localhost:8000
APP_ENV=test

# Testing
TEST_BROWSER=chrome
TEST_HEADLESS=true
TEST_TIMEOUT=30

# Security
SNYK_TOKEN=your_token_here
ZAP_API_KEY=your_key_here

# Performance
K6_VUS=100
K6_DURATION=5m

# Reporting
REPORT_DIR=./reports
DASHBOARD_PORT=8080
```

## 📝 Reports

### Generated Reports

1. **Test Report**: `reports/pytest-report.html`
2. **Coverage Report**: `reports/coverage/index.html`
3. **Pylint Report**: `reports/pylint-report.json`
4. **ESLint Report**: `reports/eslint-report.html`
5. **Snyk Report**: `reports/snyk-report.json`
6. **ZAP Report**: `reports/zap-report.html`
7. **k6 Report**: `reports/k6-results.json`
8. **Quality Dashboard**: `reports/dashboard/index.html`

### Report Retention

Reports are stored in the `reports/` directory with timestamps:

```
reports/
├── 2026-03-04_14-30-00/
│   ├── test-report.html
│   ├── coverage/
│   ├── security/
│   └── performance/
└── dashboard/
    └── index.html
```

## 🔧 Troubleshooting

### Common Issues

**Tests failing to run:**
```bash
# Check dependencies
pip list | grep pytest
npm list | grep selenium

# Reinstall
pip install -r requirements.txt --force-reinstall
```

**Browser driver issues:**
```bash
# Update webdriver
pip install --upgrade selenium webdriver-manager
```

**ZAP not found:**
```bash
# Install ZAP
brew install --cask owasp-zap

# Or download from https://www.zaproxy.org/download/
```

**k6 installation:**
```bash
# macOS
brew install k6

# Linux
sudo apt-key adv --keyserver hkp://keyserver.ubuntu.com:80 --recv-keys C5AD17C747E3415A3642D57D77C6C491D6AC1D69
echo "deb https://dl.k6.io/deb stable main" | sudo tee /etc/apt/sources.list.d/k6.list
sudo apt-get update
sudo apt-get install k6
```

## 📚 Documentation

- [Test Automation Guide](docs/TEST_AUTOMATION.md)
- [Code Quality Guide](docs/CODE_QUALITY.md)
- [Security Scanning Guide](docs/SECURITY_SCANNING.md)
- [Performance Testing Guide](docs/PERFORMANCE_TESTING.md)
- [Dashboard Guide](docs/DASHBOARD_GUIDE.md)
- [CI/CD Integration](docs/CICD_INTEGRATION.md)

## 🎓 Best Practices

### Test Automation
- Use Page Object Model for UI tests
- Keep tests independent and isolated
- Use meaningful test names
- Implement proper wait strategies
- Use test fixtures for setup/teardown

### Code Quality
- Run linters before commits
- Keep complexity under 10
- Write self-documenting code
- Follow style guides
- Use type hints

### Security
- Scan dependencies regularly
- Fix critical vulnerabilities immediately
- Use environment variables for secrets
- Implement security headers
- Regular penetration testing

### Performance
- Set realistic baselines
- Test under various loads
- Monitor resource usage
- Identify bottlenecks early
- Optimize critical paths

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Run QA suite locally
4. Ensure all checks pass
5. Submit pull request

## 📄 License

MIT License - see LICENSE file for details

## 🆘 Support

For issues or questions:
- Create an issue on GitHub
- Check documentation in `docs/`
- Review troubleshooting guide

## 🔄 Updates

Last updated: March 4, 2026
Version: 1.0.0
