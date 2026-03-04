# Monitoring and Alerting Setup Guide

## Overview

This guide covers the complete setup of monitoring and alerting for CI/CD pipelines, including metrics collection, visualization, and automated alerting.

## Architecture

```
┌─────────────────┐
│ GitHub Actions  │
│   Workflows     │
└────────┬────────┘
         │ metrics
         ▼
┌─────────────────┐     ┌──────────────┐
│   Prometheus    │────▶│   Grafana    │
│  (Metrics DB)   │     │ (Dashboard)  │
└────────┬────────┘     └──────────────┘
         │
         ▼
┌─────────────────┐     ┌──────────────┐
│  Alertmanager   │────▶│    Slack     │
│   (Alerting)    │     │ (Notifications)│
└─────────────────┘     └──────────────┘
```

## Components

### 1. Prometheus
Metrics collection and storage

### 2. Grafana
Visualization and dashboards

### 3. Alertmanager
Alert routing and notifications

### 4. Node Exporter
System metrics collection

### 5. cAdvisor
Container metrics collection

## Setup Instructions

### Step 1: Install Prometheus

**Docker Compose:**
```yaml
# docker-compose.monitoring.yml
version: '3.8'

services:
  prometheus:
    image: prom/prometheus:latest
    container_name: prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - ./monitoring/alerts:/etc/prometheus/alerts
      - prometheus-data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.console.libraries=/etc/prometheus/console_libraries'
      - '--web.console.templates=/etc/prometheus/consoles'
      - '--storage.tsdb.retention.time=30d'
      - '--web.enable-lifecycle'
    restart: unless-stopped

  alertmanager:
    image: prom/alertmanager:latest
    container_name: alertmanager
    ports:
      - "9093:9093"
    volumes:
      - ./monitoring/alertmanager.yml:/etc/alertmanager/alertmanager.yml
      - alertmanager-data:/alertmanager
    command:
      - '--config.file=/etc/alertmanager/alertmanager.yml'
      - '--storage.path=/alertmanager'
    restart: unless-stopped

  grafana:
    image: grafana/grafana:latest
    container_name: grafana
    ports:
      - "3001:3000"
    volumes:
      - grafana-data:/var/lib/grafana
      - ./monitoring/dashboards:/etc/grafana/provisioning/dashboards
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
      - GF_USERS_ALLOW_SIGN_UP=false
    restart: unless-stopped

  node-exporter:
    image: prom/node-exporter:latest
    container_name: node-exporter
    ports:
      - "9100:9100"
    command:
      - '--path.rootfs=/host'
    volumes:
      - '/:/host:ro,rslave'
    restart: unless-stopped

  cadvisor:
    image: gcr.io/cadvisor/cadvisor:latest
    container_name: cadvisor
    ports:
      - "8080:8080"
    volumes:
      - /:/rootfs:ro
      - /var/run:/var/run:ro
      - /sys:/sys:ro
      - /var/lib/docker/:/var/lib/docker:ro
      - /dev/disk/:/dev/disk:ro
    privileged: true
    restart: unless-stopped

volumes:
  prometheus-data:
  alertmanager-data:
  grafana-data:
```

**Start Services:**
```bash
docker-compose -f docker-compose.monitoring.yml up -d
```

### Step 2: Configure Prometheus

See `monitoring/prometheus.yml` for full configuration.

**Key Configurations:**
- Scrape interval: 15s
- Evaluation interval: 15s
- Retention: 30 days
- Alert rules: `monitoring/alerts/*.yml`

### Step 3: Configure Alertmanager

See `monitoring/alertmanager.yml` for full configuration.

**Alert Routing:**
- Critical alerts → #devops-critical
- Warnings → #devops-warnings
- Security → #security-alerts

### Step 4: Setup Grafana

**Access Grafana:**
```
URL: http://localhost:3001
Username: admin
Password: admin
```

**Add Prometheus Data Source:**
1. Go to Configuration → Data Sources
2. Add Prometheus
3. URL: http://prometheus:9090
4. Save & Test

**Import Dashboard:**
1. Go to Dashboards → Import
2. Upload `monitoring/dashboards/grafana-dashboard.json`
3. Select Prometheus data source
4. Import

## Metrics Collection

### Application Metrics

**Node.js (Express):**
```javascript
const promClient = require('prom-client');

// Create registry
const register = new promClient.Registry();

// Collect default metrics
promClient.collectDefaultMetrics({ register });

// Custom metrics
const httpRequestDuration = new promClient.Histogram({
  name: 'http_request_duration_seconds',
  help: 'Duration of HTTP requests in seconds',
  labelNames: ['method', 'route', 'status_code'],
  registers: [register]
});

const httpRequestTotal = new promClient.Counter({
  name: 'http_requests_total',
  help: 'Total number of HTTP requests',
  labelNames: ['method', 'route', 'status_code'],
  registers: [register]
});

// Middleware to collect metrics
app.use((req, res, next) => {
  const start = Date.now();
  
  res.on('finish', () => {
    const duration = (Date.now() - start) / 1000;
    
    httpRequestDuration
      .labels(req.method, req.route?.path || req.path, res.statusCode)
      .observe(duration);
    
    httpRequestTotal
      .labels(req.method, req.route?.path || req.path, res.statusCode)
      .inc();
  });
  
  next();
});

// Metrics endpoint
app.get('/metrics', async (req, res) => {
  res.set('Content-Type', register.contentType);
  res.end(await register.metrics());
});
```

**Python (Flask):**
```python
from prometheus_client import Counter, Histogram, generate_latest, REGISTRY
from flask import Flask, Response
import time

app = Flask(__name__)

# Metrics
request_count = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

request_duration = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration',
    ['method', 'endpoint']
)

# Middleware
@app.before_request
def before_request():
    request.start_time = time.time()

@app.after_request
def after_request(response):
    duration = time.time() - request.start_time
    
    request_count.labels(
        method=request.method,
        endpoint=request.endpoint,
        status=response.status_code
    ).inc()
    
    request_duration.labels(
        method=request.method,
        endpoint=request.endpoint
    ).observe(duration)
    
    return response

# Metrics endpoint
@app.route('/metrics')
def metrics():
    return Response(generate_latest(REGISTRY), mimetype='text/plain')
```

### CI/CD Pipeline Metrics

**GitHub Actions Metrics:**
```yaml
- name: Collect pipeline metrics
  run: |
    # Calculate duration
    START_TIME=${{ github.event.workflow_run.created_at }}
    END_TIME=$(date -u +%s)
    DURATION=$((END_TIME - START_TIME))
    
    # Send to Prometheus Pushgateway
    cat <<EOF | curl --data-binary @- http://pushgateway:9091/metrics/job/github_actions
    # TYPE github_workflow_duration_seconds gauge
    github_workflow_duration_seconds{workflow="${{ github.workflow }}",branch="${{ github.ref_name }}"} $DURATION
    # TYPE github_workflow_status gauge
    github_workflow_status{workflow="${{ github.workflow }}",status="success"} 1
    EOF
```

**Cache Metrics:**
```yaml
- name: Record cache metrics
  run: |
    if [ "${{ steps.cache.outputs.cache-hit }}" == "true" ]; then
      CACHE_HIT=1
    else
      CACHE_HIT=0
    fi
    
    echo "cache_hit_total{type=\"node_modules\"} $CACHE_HIT" | \
      curl --data-binary @- http://pushgateway:9091/metrics/job/cache
```

## Key Metrics to Monitor

### 1. Pipeline Performance

**Metrics:**
- `github_workflow_duration_seconds` - Total pipeline duration
- `github_workflow_job_duration_seconds` - Individual job duration
- `cache_hit_rate` - Cache effectiveness
- `parallel_job_count` - Number of parallel jobs

**Queries:**
```promql
# Average pipeline duration
avg(github_workflow_duration_seconds) by (workflow)

# Cache hit rate
rate(cache_hits_total[5m]) / rate(cache_requests_total[5m]) * 100

# Job duration by type
avg(github_workflow_job_duration_seconds) by (job)
```

### 2. Application Performance

**Metrics:**
- `http_request_duration_seconds` - Request latency
- `http_requests_total` - Request count
- `process_cpu_seconds_total` - CPU usage
- `process_resident_memory_bytes` - Memory usage

**Queries:**
```promql
# p95 response time
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))

# Error rate
rate(http_requests_total{status=~"5.."}[5m]) * 100

# CPU usage
rate(process_cpu_seconds_total[5m]) * 100

# Memory usage (GB)
process_resident_memory_bytes / 1024 / 1024 / 1024
```

### 3. Deployment Metrics

**Metrics:**
- `deployment_total` - Total deployments
- `deployment_duration_seconds` - Deployment duration
- `rollback_total` - Rollback count
- `deployment_success_rate` - Success percentage

**Queries:**
```promql
# Deployment frequency
rate(deployment_total[1d])

# Rollback rate
rate(rollback_total[1d]) / rate(deployment_total[1d]) * 100

# Average deployment duration
avg(deployment_duration_seconds)
```

### 4. Security Metrics

**Metrics:**
- `security_vulnerabilities_total` - Vulnerability count
- `security_scan_duration_seconds` - Scan duration
- `security_scan_failures_total` - Scan failures

**Queries:**
```promql
# Vulnerabilities by severity
sum(security_vulnerabilities_total) by (severity)

# Scan failure rate
rate(security_scan_failures_total[1h]) / rate(security_scans_total[1h]) * 100
```

## Alerting Rules

### Critical Alerts

**High Error Rate:**
```yaml
- alert: HighErrorRate
  expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.05
  for: 2m
  labels:
    severity: critical
  annotations:
    summary: "High error rate detected"
    description: "Error rate is {{ $value | humanizePercentage }}"
```

**Service Down:**
```yaml
- alert: ServiceDown
  expr: up == 0
  for: 1m
  labels:
    severity: critical
  annotations:
    summary: "Service {{ $labels.job }} is down"
    description: "Service has been down for more than 1 minute"
```

**Deployment Failed:**
```yaml
- alert: DeploymentFailed
  expr: github_workflow_run_conclusion{conclusion="failure"} == 1
  for: 1m
  labels:
    severity: critical
  annotations:
    summary: "Deployment failed"
    description: "Workflow {{ $labels.workflow }} failed"
```

### Warning Alerts

**Slow Response Time:**
```yaml
- alert: SlowResponseTime
  expr: histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m])) > 2
  for: 5m
  labels:
    severity: warning
  annotations:
    summary: "Slow response time detected"
    description: "p95 response time is {{ $value }}s"
```

**Low Cache Hit Rate:**
```yaml
- alert: LowCacheHitRate
  expr: rate(cache_hits_total[1h]) / rate(cache_requests_total[1h]) < 0.7
  for: 30m
  labels:
    severity: warning
  annotations:
    summary: "Low cache hit rate"
    description: "Cache hit rate is {{ $value | humanizePercentage }}"
```

## Dashboards

### Pipeline Performance Dashboard

**Panels:**
1. Pipeline Duration (Time Series)
2. Cache Hit Rate (Gauge)
3. Parallel Jobs (Stat)
4. Job Duration by Type (Bar Chart)
5. Deployment Frequency (Graph)
6. Success Rate (Stat)

### Application Performance Dashboard

**Panels:**
1. Request Rate (Graph)
2. Error Rate (Graph)
3. Response Time p95 (Graph)
4. CPU Usage (Graph)
5. Memory Usage (Graph)
6. Active Connections (Stat)

### Security Dashboard

**Panels:**
1. Vulnerabilities by Severity (Pie Chart)
2. Security Scan Duration (Graph)
3. Scan Success Rate (Gauge)
4. Recent Vulnerabilities (Table)

## Notifications

### Slack Integration

**Setup Webhook:**
1. Go to Slack App Directory
2. Search for "Incoming Webhooks"
3. Add to Slack
4. Choose channel
5. Copy webhook URL
6. Add to GitHub Secrets: `SLACK_WEBHOOK_URL`

**Alert Template:**
```yaml
slack_configs:
  - channel: '#devops-alerts'
    title: '{{ .GroupLabels.alertname }}'
    text: |
      {{ range .Alerts }}
      *Alert:* {{ .Annotations.summary }}
      *Description:* {{ .Annotations.description }}
      *Severity:* {{ .Labels.severity }}
      *Started:* {{ .StartsAt }}
      {{ end }}
    send_resolved: true
```

### Email Notifications

```yaml
email_configs:
  - to: 'devops@example.com'
    from: 'alerts@example.com'
    smarthost: 'smtp.gmail.com:587'
    auth_username: '${{ secrets.EMAIL_USERNAME }}'
    auth_password: '${{ secrets.EMAIL_PASSWORD }}'
    headers:
      Subject: 'Alert: {{ .GroupLabels.alertname }}'
```

## Best Practices

### 1. Metric Collection
- ✅ Use consistent naming conventions
- ✅ Add meaningful labels
- ✅ Collect at appropriate intervals
- ✅ Monitor collection overhead
- ❌ Don't collect too many metrics
- ❌ Don't use high cardinality labels

### 2. Alerting
- ✅ Set appropriate thresholds
- ✅ Use severity levels
- ✅ Include runbook links
- ✅ Test alerts regularly
- ❌ Don't over-alert
- ❌ Don't ignore alerts

### 3. Dashboards
- ✅ Focus on key metrics
- ✅ Use appropriate visualizations
- ✅ Group related metrics
- ✅ Add context and annotations
- ❌ Don't overcrowd dashboards
- ❌ Don't use vanity metrics

### 4. Retention
- ✅ Configure appropriate retention
- ✅ Archive historical data
- ✅ Monitor storage usage
- ✅ Implement data lifecycle
- ❌ Don't keep data indefinitely
- ❌ Don't lose important history

## Troubleshooting

### Issue: Metrics not appearing

**Check:**
1. Prometheus target status
2. Application metrics endpoint
3. Firewall rules
4. Network connectivity

**Solution:**
```bash
# Check Prometheus targets
curl http://localhost:9090/api/v1/targets

# Test metrics endpoint
curl http://api:3000/metrics

# Check Prometheus logs
docker logs prometheus
```

### Issue: Alerts not firing

**Check:**
1. Alert rules syntax
2. Alertmanager configuration
3. Notification channels
4. Alert evaluation

**Solution:**
```bash
# Validate alert rules
promtool check rules monitoring/alerts/*.yml

# Check Alertmanager status
curl http://localhost:9093/api/v2/status

# Test alert
curl -X POST http://localhost:9093/api/v1/alerts
```

### Issue: Dashboard not loading

**Check:**
1. Grafana data source
2. Dashboard JSON
3. Prometheus connectivity
4. Query syntax

**Solution:**
```bash
# Test data source
curl http://grafana:3000/api/datasources

# Check Grafana logs
docker logs grafana

# Validate queries in Prometheus
curl 'http://localhost:9090/api/v1/query?query=up'
```

## Maintenance

### Regular Tasks

**Daily:**
- [ ] Review critical alerts
- [ ] Check dashboard health
- [ ] Monitor disk usage

**Weekly:**
- [ ] Review alert trends
- [ ] Update dashboards
- [ ] Check retention policies

**Monthly:**
- [ ] Review and update alerts
- [ ] Optimize queries
- [ ] Archive old data
- [ ] Update documentation

## Resources

- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Documentation](https://grafana.com/docs/)
- [Alertmanager Documentation](https://prometheus.io/docs/alerting/latest/alertmanager/)
- [PromQL Basics](https://prometheus.io/docs/prometheus/latest/querying/basics/)
- [Grafana Dashboards](https://grafana.com/grafana/dashboards/)
