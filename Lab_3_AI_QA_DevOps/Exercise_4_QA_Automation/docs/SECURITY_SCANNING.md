# Security Scanning Guide

Comprehensive guide to automated security scanning with OWASP ZAP and Snyk.

## Overview

The QA system includes multiple security scanning tools:

- **Snyk**: Dependency vulnerability scanning
- **OWASP ZAP**: Dynamic application security testing (DAST)
- **Safety**: Python dependency security
- **Bandit**: Python security linting
- **npm audit**: Node.js dependency security

## Snyk - Dependency Scanning

Snyk identifies vulnerabilities in dependencies.

### Installation

```bash
# Install Snyk CLI
npm install -g snyk

# Authenticate
snyk auth
```

### Running Snyk

```bash
# Test for vulnerabilities
snyk test

# Test and generate JSON report
snyk test --json > reports/security/snyk-report.json

# Monitor project (continuous monitoring)
snyk monitor

# Test specific package manager
snyk test --file=requirements.txt
snyk test --file=package.json
```

### Understanding Results

```json
{
  "vulnerabilities": [
    {
      "id": "SNYK-PYTHON-FLASK-1234567",
      "title": "Cross-site Scripting (XSS)",
      "severity": "high",
      "packageName": "flask",
      "version": "1.0.0",
      "fixedIn": ["1.1.0"]
    }
  ]
}
```

**Severity Levels:**
- **Critical**: Immediate action required
- **High**: Fix as soon as possible
- **Medium**: Fix in next release
- **Low**: Fix when convenient

### Fixing Vulnerabilities

```bash
# Show fix advice
snyk test

# Auto-fix (if available)
snyk fix

# Update specific package
pip install flask==1.1.0
```

### Ignoring Vulnerabilities

Create `.snyk` file:

```yaml
# Snyk (https://snyk.io) policy file
version: v1.19.0
ignore:
  SNYK-PYTHON-FLASK-1234567:
    - '*':
        reason: False positive
        expires: 2024-12-31T00:00:00.000Z
```

### CI/CD Integration

```yaml
# GitHub Actions
- name: Run Snyk
  uses: snyk/actions/python@master
  env:
    SNYK_TOKEN: ${{ secrets.SNYK_TOKEN }}
  with:
    args: --severity-threshold=high
```

## OWASP ZAP - Dynamic Scanning

ZAP performs dynamic security testing on running applications.

### Installation

```bash
# macOS
brew install --cask owasp-zap

# Linux
wget https://github.com/zaproxy/zaproxy/releases/download/v2.14.0/ZAP_2.14.0_Linux.tar.gz
tar -xvf ZAP_2.14.0_Linux.tar.gz
```

### Running ZAP

#### Baseline Scan

Quick scan for common vulnerabilities:

```bash
zap-baseline.py \
  -t http://localhost:8000 \
  -r reports/security/zap-report.html \
  -J reports/security/zap-report.json
```

#### Full Scan

Comprehensive scan (slower):

```bash
zap-full-scan.py \
  -t http://localhost:8000 \
  -r reports/security/zap-report.html
```

#### API Scan

Scan API endpoints:

```bash
zap-api-scan.py \
  -t http://localhost:8000/openapi.json \
  -f openapi \
  -r reports/security/zap-api-report.html
```

### Understanding Results

ZAP reports include:

**Risk Levels:**
- **High**: Critical security issues
- **Medium**: Important security issues
- **Low**: Minor security issues
- **Informational**: Best practice recommendations

**Common Findings:**

1. **Cross-Site Scripting (XSS)**
   - User input not sanitized
   - Output not encoded

2. **SQL Injection**
   - Database queries not parameterized
   - User input directly in queries

3. **Cross-Site Request Forgery (CSRF)**
   - Missing CSRF tokens
   - State-changing operations without validation

4. **Security Headers Missing**
   - No Content-Security-Policy
   - No X-Frame-Options
   - No X-Content-Type-Options

### Fixing Common Issues

#### XSS Prevention

```python
# Bad
@app.route('/search')
def search():
    query = request.args.get('q')
    return f"<h1>Results for: {query}</h1>"

# Good
from markupsafe import escape

@app.route('/search')
def search():
    query = request.args.get('q')
    return f"<h1>Results for: {escape(query)}</h1>"
```

#### SQL Injection Prevention

```python
# Bad
cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")

# Good
cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
```

#### CSRF Protection

```python
from flask_wtf.csrf import CSRFProtect

app = Flask(__name__)
csrf = CSRFProtect(app)
```

#### Security Headers

```python
@app.after_request
def add_security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Content-Security-Policy'] = "default-src 'self'"
    return response
```

## Safety - Python Dependencies

Safety checks Python dependencies for known vulnerabilities.

### Running Safety

```bash
# Check dependencies
safety check

# Generate JSON report
safety check --json > reports/security/safety-report.json

# Check specific file
safety check --file requirements.txt
```

### Fixing Issues

```bash
# Update vulnerable package
pip install --upgrade package-name

# Or specify version
pip install package-name==safe-version
```

## Bandit - Python Security Linting

Bandit finds common security issues in Python code.

### Running Bandit

```bash
# Scan all Python files
bandit -r src/

# Generate JSON report
bandit -r src/ -f json -o reports/security/bandit-report.json

# Show only high severity
bandit -r src/ -ll
```

### Common Issues

#### Hardcoded Passwords

```python
# Bad - B105
PASSWORD = "mysecretpassword"

# Good
import os
PASSWORD = os.getenv('PASSWORD')
```

#### SQL Injection

```python
# Bad - B608
query = "SELECT * FROM users WHERE id = " + user_id

# Good
query = "SELECT * FROM users WHERE id = ?"
cursor.execute(query, (user_id,))
```

#### Insecure Random

```python
# Bad - B311
import random
token = random.randint(1000, 9999)

# Good
import secrets
token = secrets.randbelow(9000) + 1000
```

#### Eval Usage

```python
# Bad - B307
result = eval(user_input)

# Good
import ast
result = ast.literal_eval(user_input)
```

### Ignoring Issues

```python
# Ignore specific issue
password = "test"  # nosec B105

# Ignore all Bandit checks
def dangerous_function():  # nosec
    pass
```

## npm audit - Node.js Security

Check Node.js dependencies for vulnerabilities.

### Running npm audit

```bash
# Check for vulnerabilities
npm audit

# Generate JSON report
npm audit --json > reports/security/npm-audit.json

# Fix automatically
npm audit fix

# Force fix (may break compatibility)
npm audit fix --force
```

## Security Best Practices

### 1. Input Validation

```python
def validate_email(email: str) -> bool:
    """Validate email format."""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

@app.route('/register', methods=['POST'])
def register():
    email = request.json.get('email')
    if not validate_email(email):
        return jsonify({'error': 'Invalid email'}), 400
```

### 2. Output Encoding

```python
from markupsafe import escape

@app.route('/profile')
def profile():
    username = get_username()
    return f"<h1>Welcome {escape(username)}</h1>"
```

### 3. Parameterized Queries

```python
# Good
cursor.execute(
    "SELECT * FROM users WHERE username = ? AND password = ?",
    (username, hashed_password)
)
```

### 4. Secure Password Storage

```python
from werkzeug.security import generate_password_hash, check_password_hash

# Store password
hashed = generate_password_hash(password)

# Verify password
if check_password_hash(hashed, password):
    # Login successful
    pass
```

### 5. Use Environment Variables

```python
import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv('SECRET_KEY')
DATABASE_URL = os.getenv('DATABASE_URL')
```

### 6. Implement Rate Limiting

```python
from flask_limiter import Limiter

limiter = Limiter(app, key_func=lambda: request.remote_addr)

@app.route('/api/login', methods=['POST'])
@limiter.limit("5 per minute")
def login():
    pass
```

### 7. Enable HTTPS

```python
from flask_talisman import Talisman

Talisman(app, force_https=True)
```

### 8. Validate File Uploads

```python
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type'}), 400
```

## Security Checklist

- [ ] All dependencies scanned with Snyk
- [ ] No critical vulnerabilities
- [ ] Dynamic scan with OWASP ZAP completed
- [ ] Security headers implemented
- [ ] Input validation on all endpoints
- [ ] Output encoding for user data
- [ ] Parameterized database queries
- [ ] Secure password storage
- [ ] Environment variables for secrets
- [ ] Rate limiting on sensitive endpoints
- [ ] HTTPS enforced
- [ ] File upload validation
- [ ] CSRF protection enabled
- [ ] Authentication implemented
- [ ] Authorization checks in place

## Continuous Security

### Scheduled Scans

```bash
# Cron job for daily scans
0 2 * * * cd /path/to/project && ./scripts/run_security_scan.sh
```

### GitHub Actions

```yaml
name: Security Scan
on:
  schedule:
    - cron: '0 2 * * *'  # Daily at 2 AM
  push:
    branches: [main]

jobs:
  security:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run Snyk
        uses: snyk/actions/python@master
        env:
          SNYK_TOKEN: ${{ secrets.SNYK_TOKEN }}
      - name: Run Bandit
        run: |
          pip install bandit
          bandit -r src/
```

## Reporting Vulnerabilities

When vulnerabilities are found:

1. **Assess severity**
2. **Create ticket/issue**
3. **Prioritize fix**
4. **Test fix**
5. **Deploy patch**
6. **Verify resolution**
7. **Document in changelog**

## Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Snyk Documentation](https://docs.snyk.io/)
- [OWASP ZAP Documentation](https://www.zaproxy.org/docs/)
- [Bandit Documentation](https://bandit.readthedocs.io/)
- [Security Best Practices](https://cheatsheetseries.owasp.org/)
