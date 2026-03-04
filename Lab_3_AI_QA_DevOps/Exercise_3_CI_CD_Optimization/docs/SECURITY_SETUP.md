# Security Scanning Setup Guide

## Overview

This guide covers the implementation of comprehensive security scanning in the CI/CD pipeline, including dependency scanning, SAST, and container image scanning.

## Security Scanning Tools

### 1. Snyk - Dependency Vulnerability Scanning

#### Setup

**Prerequisites:**
- Snyk account (free tier available)
- Snyk API token

**Configuration:**
```yaml
security-dependencies:
  runs-on: ubuntu-latest
  steps:
    - uses: actions/checkout@v4
    
    - name: Run Snyk to check for vulnerabilities
      uses: snyk/actions/node@master
      continue-on-error: true
      env:
        SNYK_TOKEN: ${{ secrets.SNYK_TOKEN }}
      with:
        args: --severity-threshold=high
```

**GitHub Secret Setup:**
```bash
# Get your Snyk token from https://app.snyk.io/account
gh secret set SNYK_TOKEN
```

**Features:**
- Dependency vulnerability detection
- License compliance checking
- Fix suggestions
- Continuous monitoring

**Severity Levels:**
- Critical: Immediate action required
- High: Fix within 7 days
- Medium: Fix within 30 days
- Low: Fix when convenient

### 2. npm audit - Node.js Security

#### Setup

```yaml
- name: Run npm audit
  run: npm audit --audit-level=moderate
  working-directory: .
  continue-on-error: true
```

**Audit Levels:**
- `info`: All vulnerabilities
- `low`: Low and above
- `moderate`: Moderate and above (recommended)
- `high`: High and critical only
- `critical`: Critical only

**Fix Vulnerabilities:**
```bash
# Automatic fix
npm audit fix

# Force fix (may introduce breaking changes)
npm audit fix --force

# Generate report
npm audit --json > audit-report.json
```

### 3. Bandit - Python SAST

#### Setup

```yaml
- name: Setup Python
  uses: actions/setup-python@v5
  with:
    python-version: '3.11'

- name: Install Bandit
  run: pip install bandit

- name: Run Bandit security scan
  run: bandit -r src/ -f json -o bandit-report.json
  continue-on-error: true
```

**Configuration File (`.bandit`):**
```yaml
exclude_dirs:
  - /tests
  - /venv
  - /.venv

tests:
  - B201  # Flask debug mode
  - B301  # Pickle usage
  - B302  # Marshal usage
  - B303  # MD5 usage
  - B304  # Insecure ciphers
  - B305  # Insecure cipher modes
  - B306  # mktemp usage
  - B307  # eval usage
  - B308  # mark_safe usage
  - B309  # HTTPSConnection
  - B310  # urllib.urlopen
  - B311  # Random usage
  - B312  # Telnet usage
  - B313  # XML parsing
  - B314  # XML element tree
  - B315  # XML expat
  - B316  # XML sax
  - B317  # XML minidom
  - B318  # XML etree
  - B319  # XML pulldom
  - B320  # XML lxml
  - B321  # FTP usage
  - B322  # Input usage
  - B323  # Unverified SSL
  - B324  # Insecure hash
  - B325  # Tempfile
  - B401  # Import telnetlib
  - B402  # Import ftplib
  - B403  # Import pickle
  - B404  # Import subprocess
  - B405  # Import xml.etree
  - B406  # Import xml.sax
  - B407  # Import xml.expat
  - B408  - Import xml.minidom
  - B409  # Import xml.pulldom
  - B410  # Import lxml
  - B411  # Import xmlrpclib
  - B412  # Import httpoxy
  - B501  # Request with verify=False
  - B502  # SSL with bad version
  - B503  # SSL with bad defaults
  - B504  # SSL with no version
  - B505  # Weak cryptographic key
  - B506  # YAML load
  - B507  # SSH no host key verification
  - B601  # Paramiko calls
  - B602  # Shell injection
  - B603  # Subprocess without shell
  - B604  # Shell true
  - B605  # Shell string
  - B606  # No shell
  - B607  # Partial path
  - B608  # SQL injection
  - B609  # Wildcard injection
  - B610  # Django extra
  - B611  # Django raw SQL

severity:
  - medium
  - high
```

### 4. CodeQL - Advanced SAST

#### Setup

```yaml
security-sast:
  runs-on: ubuntu-latest
  permissions:
    security-events: write
    actions: read
    contents: read
  
  steps:
    - uses: actions/checkout@v4
    
    - name: Initialize CodeQL
      uses: github/codeql-action/init@v3
      with:
        languages: javascript, python
        queries: security-and-quality
    
    - name: Autobuild
      uses: github/codeql-action/autobuild@v3
    
    - name: Perform CodeQL Analysis
      uses: github/codeql-action/analyze@v3
```

**Supported Languages:**
- JavaScript/TypeScript
- Python
- Java
- C/C++
- C#
- Go
- Ruby

**Query Suites:**
- `security-extended`: Extended security queries
- `security-and-quality`: Security + code quality
- `code-scanning`: Default code scanning queries

**Custom Queries:**
```yaml
- name: Initialize CodeQL
  uses: github/codeql-action/init@v3
  with:
    languages: javascript
    queries: |
      security-and-quality
      ./custom-queries/
```

### 5. Trivy - Container Image Scanning

#### Setup

```yaml
scan-docker:
  runs-on: ubuntu-latest
  steps:
    - name: Run Trivy vulnerability scanner
      uses: aquasecurity/trivy-action@master
      with:
        image-ref: 'myapp:latest'
        format: 'sarif'
        output: 'trivy-results.sarif'
        severity: 'CRITICAL,HIGH'
    
    - name: Upload Trivy results to GitHub Security
      uses: github/codeql-action/upload-sarif@v3
      with:
        sarif_file: 'trivy-results.sarif'
```

**Scan Types:**
- OS packages
- Application dependencies
- Known vulnerabilities (CVEs)
- Misconfigurations
- Secrets in images

**Configuration File (`trivy.yaml`):**
```yaml
severity:
  - CRITICAL
  - HIGH
  - MEDIUM

vulnerability:
  type:
    - os
    - library

ignore-unfixed: true

timeout: 10m
```

## Security Workflow Integration

### Complete Security Pipeline

```yaml
name: Security Scanning

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]
  schedule:
    - cron: '0 0 * * 0'  # Weekly scan

jobs:
  dependency-scan:
    name: Dependency Scanning
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '18'
      
      - name: Install dependencies
        run: npm ci
      
      - name: npm audit
        run: npm audit --audit-level=moderate
        continue-on-error: true
      
      - name: Snyk scan
        uses: snyk/actions/node@master
        env:
          SNYK_TOKEN: ${{ secrets.SNYK_TOKEN }}
        continue-on-error: true

  sast-scan:
    name: SAST Scanning
    runs-on: ubuntu-latest
    permissions:
      security-events: write
    steps:
      - uses: actions/checkout@v4
      
      - name: CodeQL Analysis
        uses: github/codeql-action/init@v3
        with:
          languages: javascript, python
      
      - uses: github/codeql-action/autobuild@v3
      - uses: github/codeql-action/analyze@v3
      
      - name: Bandit scan
        run: |
          pip install bandit
          bandit -r src/ -f json -o bandit-report.json
        continue-on-error: true

  container-scan:
    name: Container Scanning
    runs-on: ubuntu-latest
    needs: [dependency-scan, sast-scan]
    steps:
      - uses: actions/checkout@v4
      
      - name: Build image
        run: docker build -t myapp:${{ github.sha }} .
      
      - name: Trivy scan
        uses: aquasecurity/trivy-action@master
        with:
          image-ref: 'myapp:${{ github.sha }}'
          format: 'sarif'
          output: 'trivy-results.sarif'
      
      - name: Upload results
        uses: github/codeql-action/upload-sarif@v3
        with:
          sarif_file: 'trivy-results.sarif'
```

## Security Policies

### Vulnerability Response Times

| Severity | Response Time | Action Required |
|----------|---------------|-----------------|
| Critical | Immediate | Block deployment |
| High | 7 days | Fix before next release |
| Medium | 30 days | Plan fix |
| Low | 90 days | Fix when convenient |

### Blocking vs Non-Blocking

**Blocking Scans (fail pipeline):**
- Critical vulnerabilities in production dependencies
- High severity with known exploits
- Secrets in code or images

**Non-Blocking Scans (warn only):**
- Low/Medium severity issues
- Development dependencies
- False positives (after review)

### Configuration

```yaml
- name: Check vulnerabilities
  run: |
    CRITICAL=$(jq '.vulnerabilities | map(select(.severity=="critical")) | length' scan-results.json)
    if [ "$CRITICAL" -gt 0 ]; then
      echo "❌ Critical vulnerabilities found: $CRITICAL"
      exit 1
    fi
```

## Secrets Management

### GitHub Secrets

**Required Secrets:**
```bash
# Snyk
gh secret set SNYK_TOKEN

# Docker Hub
gh secret set DOCKER_USERNAME
gh secret set DOCKER_PASSWORD

# Slack
gh secret set SLACK_WEBHOOK_URL

# Deployment
gh secret set DEPLOY_SSH_KEY
gh secret set DATABASE_URL
```

### Secret Scanning

**Enable GitHub Secret Scanning:**
1. Go to repository Settings
2. Security & analysis
3. Enable "Secret scanning"
4. Enable "Push protection"

**Custom Patterns:**
```yaml
# .github/secret_scanning.yml
patterns:
  - name: Internal API Key
    regex: 'INTERNAL_API_[A-Za-z0-9]{32}'
    
  - name: Database Password
    regex: 'DB_PASS=[A-Za-z0-9!@#$%^&*]{16,}'
```

## Security Notifications

### Slack Integration

```yaml
- name: Send security alert
  if: failure()
  uses: slackapi/slack-github-action@v1
  with:
    webhook: ${{ secrets.SLACK_WEBHOOK_URL }}
    payload: |
      {
        "text": "🔒 Security Scan Failed",
        "blocks": [
          {
            "type": "section",
            "text": {
              "type": "mrkdwn",
              "text": "*Security Alert*\n\nVulnerabilities detected in ${{ github.repository }}\n*Branch:* ${{ github.ref_name }}\n*Commit:* ${{ github.sha }}\n\n<${{ github.server_url }}/${{ github.repository }}/security|View Security Tab>"
            }
          }
        ]
      }
```

### Email Notifications

```yaml
- name: Send email alert
  if: failure()
  uses: dawidd6/action-send-mail@v3
  with:
    server_address: smtp.gmail.com
    server_port: 465
    username: ${{ secrets.EMAIL_USERNAME }}
    password: ${{ secrets.EMAIL_PASSWORD }}
    subject: Security Alert - ${{ github.repository }}
    to: security@example.com
    from: github-actions@example.com
    body: |
      Security vulnerabilities detected.
      
      Repository: ${{ github.repository }}
      Branch: ${{ github.ref_name }}
      Commit: ${{ github.sha }}
      
      Please review the security tab for details.
```

## Security Dashboard

### GitHub Security Tab

Access security findings:
1. Go to repository
2. Click "Security" tab
3. View "Vulnerability alerts"
4. Review "Code scanning alerts"
5. Check "Secret scanning alerts"

### Metrics to Track

- Total vulnerabilities by severity
- Time to remediate
- False positive rate
- Scan coverage
- Dependency freshness

## Best Practices

### 1. Regular Scanning
- ✅ Scan on every PR
- ✅ Schedule weekly scans
- ✅ Scan after dependency updates
- ✅ Continuous monitoring

### 2. Vulnerability Management
- ✅ Prioritize by severity
- ✅ Track remediation time
- ✅ Document false positives
- ✅ Regular security reviews

### 3. Dependency Management
- ✅ Keep dependencies updated
- ✅ Use lock files
- ✅ Review dependency changes
- ✅ Minimize dependencies

### 4. Container Security
- ✅ Use minimal base images
- ✅ Scan regularly
- ✅ Update base images
- ✅ Remove unnecessary packages

### 5. Secret Management
- ✅ Never commit secrets
- ✅ Use GitHub Secrets
- ✅ Rotate secrets regularly
- ✅ Enable secret scanning

## Troubleshooting

### Common Issues

**Issue: Snyk scan fails with authentication error**
```bash
# Solution: Verify token is set correctly
gh secret list | grep SNYK_TOKEN
```

**Issue: Too many false positives**
```yaml
# Solution: Configure ignore patterns
- name: Snyk scan
  with:
    args: --severity-threshold=high --exclude-base-image-vulns
```

**Issue: CodeQL timeout**
```yaml
# Solution: Increase timeout
- name: Initialize CodeQL
  with:
    debug: true
    ram: 16384
```

**Issue: Trivy scan too slow**
```yaml
# Solution: Use cache
- name: Cache Trivy DB
  uses: actions/cache@v4
  with:
    path: ~/.cache/trivy
    key: trivy-db
```

## Compliance

### Standards Supported
- OWASP Top 10
- CWE (Common Weakness Enumeration)
- CVE (Common Vulnerabilities and Exposures)
- PCI DSS
- SOC 2
- GDPR

### Reporting
- Generate compliance reports
- Track security metrics
- Audit trail
- Vulnerability disclosure

## Resources

- [Snyk Documentation](https://docs.snyk.io/)
- [npm audit](https://docs.npmjs.com/cli/v8/commands/npm-audit)
- [Bandit Documentation](https://bandit.readthedocs.io/)
- [CodeQL Documentation](https://codeql.github.com/docs/)
- [Trivy Documentation](https://aquasecurity.github.io/trivy/)
- [GitHub Security](https://docs.github.com/en/code-security)
