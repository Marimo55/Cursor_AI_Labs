# Quick Start Guide

Get up and running with the QA Automation System in minutes.

## Prerequisites

- Python 3.8+
- Node.js 16+
- Git

## Installation

### 1. Clone and Navigate

```bash
cd Exercise_4_QA_Automation
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Install Node.js Dependencies

```bash
npm install
```

### 4. Configure Environment

```bash
cp .env.example .env
# Edit .env with your settings
```

## Running the QA Suite

### Complete Suite

Run all QA checks with a single command:

```bash
./scripts/run_all_qa.sh
```

This will:
1. Run all tests with coverage
2. Perform code quality checks
3. Execute security scans
4. Run performance tests
5. Generate quality dashboard

### Individual Components

Run specific checks:

```bash
# Tests only
./scripts/run_tests.sh

# Code quality only
./scripts/run_quality_checks.sh

# Security only
./scripts/run_security_scan.sh

# Performance only
./scripts/run_performance.sh
```

## Viewing Results

### Quality Dashboard

Open the comprehensive dashboard:

```bash
open reports/dashboard/index.html
```

### Individual Reports

- **Test Report**: `reports/pytest-report.html`
- **Coverage**: `reports/coverage/index.html`
- **Code Quality**: `reports/pylint-report.txt`
- **Security**: `reports/security/zap-report.html`
- **Performance**: `reports/performance/k6-results.json`

## Running the Sample Application

The QA system includes a sample Flask application for testing:

```bash
# Install Flask
pip install flask pyjwt python-dotenv

# Run application
python src/app/main.py
```

Application will be available at `http://localhost:8000`

## Running Tests Against the Application

1. Start the application:
```bash
python src/app/main.py &
```

2. Run tests:
```bash
./scripts/run_tests.sh
```

3. Run performance tests:
```bash
./scripts/run_performance.sh
```

## Common Issues

### Chrome/Firefox Driver Not Found

Install webdriver-manager:
```bash
pip install webdriver-manager
```

### k6 Not Installed

Install k6:
```bash
# macOS
brew install k6

# Linux
sudo apt-key adv --keyserver hkp://keyserver.ubuntu.com:80 --recv-keys C5AD17C747E3415A3642D57D77C6C491D6AC1D69
echo "deb https://dl.k6.io/deb stable main" | sudo tee /etc/apt/sources.list.d/k6.list
sudo apt-get update
sudo apt-get install k6
```

### OWASP ZAP Not Found

Install ZAP:
```bash
# macOS
brew install --cask owasp-zap

# Or download from https://www.zaproxy.org/download/
```

## Next Steps

- Review [Test Automation Guide](TEST_AUTOMATION.md)
- Configure [CI/CD Integration](CICD_INTEGRATION.md)
- Customize quality thresholds in `.env`
- Add your own test cases

## Support

For issues or questions:
- Check documentation in `docs/`
- Review logs in `reports/logs/`
- See troubleshooting in main README
