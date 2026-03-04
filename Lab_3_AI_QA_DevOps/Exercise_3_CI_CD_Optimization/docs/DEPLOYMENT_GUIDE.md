# Blue-Green Deployment Guide

## Overview

This guide covers the implementation and operation of blue-green deployment strategy with automated health checks, gradual traffic shifting, and automated rollback capabilities.

## What is Blue-Green Deployment?

Blue-green deployment is a technique that reduces downtime and risk by running two identical production environments called Blue and Green:

- **Blue**: Currently running production version
- **Green**: New version being deployed

## Benefits

- ✅ Zero-downtime deployments
- ✅ Instant rollback capability
- ✅ Production validation before full rollout
- ✅ Reduced deployment risk
- ✅ Easy testing in production-like environment

## Architecture

```
                    Load Balancer
                         |
          +--------------+---------------+
          |                              |
    Blue Environment              Green Environment
    (Current: v1.0)              (New: v1.1)
          |                              |
    [API Servers]                  [API Servers]
    [Workers]                      [Workers]
    [Database]                     [Database]
```

## Deployment Flow

### Phase 1: Preparation
1. Verify Blue environment is healthy
2. Build new version (Green)
3. Deploy to Green environment
4. Run automated tests

### Phase 2: Validation
1. Health checks on Green
2. Smoke tests
3. Integration tests
4. Performance validation

### Phase 3: Traffic Shift
1. Route 10% traffic to Green
2. Monitor metrics for 5 minutes
3. Check error rates and response times
4. Gradually increase if healthy

### Phase 4: Full Switch
1. Route 100% traffic to Green
2. Final health checks
3. Keep Blue for rollback
4. Monitor for issues

### Phase 5: Cleanup
1. Monitor Green for 24 hours
2. Decommission Blue if stable
3. Green becomes new Blue

## Implementation

### GitHub Actions Workflow

```yaml
deploy-staging:
  name: Deploy to Green (Staging)
  runs-on: ubuntu-latest
  environment:
    name: staging
    url: https://green.example.com
  
  steps:
    - uses: actions/checkout@v4
    
    - name: Deploy to Green environment
      run: ./deployment/blue-green/deploy.sh
      env:
        ENVIRONMENT: green
        VERSION: ${{ github.sha }}
    
    - name: Wait for deployment
      run: sleep 30
    
    - name: Health checks
      id: health
      run: |
        ./deployment/health-checks/health-check.sh
        if [ $? -ne 0 ]; then
          echo "Health checks failed"
          exit 1
        fi
    
    - name: Smoke tests
      run: |
        npm run test:smoke
    
    - name: Shift 10% traffic
      run: |
        ./deployment/blue-green/shift-traffic.sh 10
    
    - name: Monitor metrics
      timeout-minutes: 5
      run: |
        ./deployment/blue-green/monitor.sh 300

deploy-production:
  name: Switch to Green (Production)
  needs: deploy-staging
  runs-on: ubuntu-latest
  environment:
    name: production
    url: https://app.example.com
  
  steps:
    - uses: actions/checkout@v4
    
    - name: Switch 100% traffic to Green
      run: |
        ./deployment/blue-green/shift-traffic.sh 100
    
    - name: Final health check
      run: |
        ./deployment/health-checks/health-check.sh
    
    - name: Mark deployment successful
      run: |
        echo "Deployment successful"
        echo "Green is now production"
        echo "Blue kept for rollback"
```

### Deployment Script

```bash
#!/bin/bash
# deployment/blue-green/deploy.sh

set -euo pipefail

ENVIRONMENT=${ENVIRONMENT:-green}
VERSION=${VERSION:-latest}

log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $*"
}

# Deploy to Green environment
deploy_green() {
    log "Deploying version $VERSION to Green environment..."
    
    # Update container images
    docker pull myapp-api:$VERSION
    docker pull myapp-worker:$VERSION
    
    # Deploy with docker-compose
    export VERSION=$VERSION
    docker-compose -f docker-compose.green.yml up -d
    
    log "Green environment deployed"
}

# Wait for services to be ready
wait_for_ready() {
    log "Waiting for services to be ready..."
    
    local max_attempts=30
    local attempt=0
    
    while [ $attempt -lt $max_attempts ]; do
        if curl -sf http://green.example.com/health/ready > /dev/null; then
            log "Services are ready"
            return 0
        fi
        
        attempt=$((attempt + 1))
        log "Waiting... ($attempt/$max_attempts)"
        sleep 10
    done
    
    log "ERROR: Services failed to become ready"
    return 1
}

# Main execution
main() {
    log "=== Starting Blue-Green Deployment ==="
    
    deploy_green
    wait_for_ready
    
    log "=== Deployment Complete ==="
}

main "$@"
```

### Traffic Shifting Script

```bash
#!/bin/bash
# deployment/blue-green/shift-traffic.sh

set -euo pipefail

PERCENTAGE=${1:-10}

log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $*"
}

shift_traffic() {
    local green_weight=$1
    local blue_weight=$((100 - green_weight))
    
    log "Shifting traffic: Blue ${blue_weight}%, Green ${green_weight}%"
    
    # Update load balancer configuration
    # Example for nginx
    cat > /etc/nginx/conf.d/upstream.conf << EOF
upstream backend {
    server blue.example.com:3000 weight=${blue_weight};
    server green.example.com:3000 weight=${green_weight};
}
EOF
    
    # Reload nginx
    nginx -s reload
    
    log "Traffic shift complete"
}

main() {
    if [ "$PERCENTAGE" -lt 0 ] || [ "$PERCENTAGE" -gt 100 ]; then
        echo "ERROR: Percentage must be between 0 and 100"
        exit 1
    fi
    
    shift_traffic "$PERCENTAGE"
}

main "$@"
```

## Health Checks

### Types of Health Checks

#### 1. Liveness Check
Determines if the application is running.

```bash
curl -f http://green.example.com/health/live
```

#### 2. Readiness Check
Determines if the application is ready to receive traffic.

```bash
curl -f http://green.example.com/health/ready
```

#### 3. Startup Check
Determines if the application has started successfully.

```bash
curl -f http://green.example.com/health
```

### Health Check Endpoints

```javascript
// src/api/server.js

app.get('/health', (req, res) => {
  res.json({
    status: 'healthy',
    version: process.env.APP_VERSION,
    uptime: process.uptime(),
    timestamp: new Date().toISOString()
  });
});

app.get('/health/ready', (req, res) => {
  // Check dependencies
  const checks = {
    database: checkDatabase(),
    cache: checkCache(),
    external_api: checkExternalAPI()
  };
  
  const allHealthy = Object.values(checks).every(c => c === true);
  
  res.status(allHealthy ? 200 : 503).json({
    status: allHealthy ? 'ready' : 'not ready',
    checks
  });
});

app.get('/health/live', (req, res) => {
  res.json({
    status: 'alive',
    timestamp: new Date().toISOString()
  });
});
```

### Health Check Script

```bash
#!/bin/bash
# deployment/health-checks/health-check.sh

set -euo pipefail

API_URL=${API_URL:-http://green.example.com}
RETRIES=${RETRIES:-10}
INTERVAL=${INTERVAL:-5}

check_health() {
    local endpoint=$1
    local name=$2
    
    echo "Checking $name..."
    
    for i in $(seq 1 $RETRIES); do
        if curl -sf "$API_URL$endpoint" > /dev/null; then
            echo "✓ $name is healthy"
            return 0
        fi
        
        echo "  Attempt $i/$RETRIES failed, retrying in ${INTERVAL}s..."
        sleep $INTERVAL
    done
    
    echo "✗ $name check failed after $RETRIES attempts"
    return 1
}

main() {
    echo "=== Health Check Report ==="
    echo "Target: $API_URL"
    echo "Time: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo ""
    
    local failed=0
    
    check_health "/health" "Basic health" || ((failed++))
    check_health "/health/ready" "Readiness" || ((failed++))
    check_health "/health/live" "Liveness" || ((failed++))
    
    echo ""
    if [ $failed -eq 0 ]; then
        echo "✓ All health checks passed"
        exit 0
    else
        echo "✗ $failed health check(s) failed"
        exit 1
    fi
}

main "$@"
```

## Monitoring During Deployment

### Metrics to Monitor

1. **Error Rate**
   - Target: < 1%
   - Alert threshold: > 5%
   - Critical threshold: > 10%

2. **Response Time (p95)**
   - Target: < 500ms
   - Alert threshold: > 2s
   - Critical threshold: > 5s

3. **Request Rate**
   - Monitor for anomalies
   - Compare with baseline

4. **Resource Usage**
   - CPU: < 70%
   - Memory: < 80%
   - Disk: < 85%

### Monitoring Script

```bash
#!/bin/bash
# deployment/blue-green/monitor.sh

set -euo pipefail

DURATION=${1:-300}  # 5 minutes default
PROMETHEUS_URL=${PROMETHEUS_URL:-http://localhost:9090}

log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $*"
}

get_metric() {
    local query=$1
    curl -s "$PROMETHEUS_URL/api/v1/query?query=$query" | \
        jq -r '.data.result[0].value[1] // "0"'
}

check_metrics() {
    local error_rate=$(get_metric 'rate(http_requests_total{status=~"5.."}[5m])')
    local response_time=$(get_metric 'histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))')
    
    log "Error Rate: ${error_rate}%"
    log "Response Time (p95): ${response_time}ms"
    
    # Check thresholds
    if (( $(echo "$error_rate > 0.05" | bc -l) )); then
        log "ERROR: Error rate exceeded threshold"
        return 1
    fi
    
    if (( $(echo "$response_time > 2" | bc -l) )); then
        log "ERROR: Response time exceeded threshold"
        return 1
    fi
    
    return 0
}

main() {
    log "=== Starting Metrics Monitoring ==="
    log "Duration: ${DURATION}s"
    
    local start_time=$(date +%s)
    local end_time=$((start_time + DURATION))
    
    while [ $(date +%s) -lt $end_time ]; do
        if ! check_metrics; then
            log "Metrics check failed - triggering rollback"
            exit 1
        fi
        
        sleep 30
    done
    
    log "=== Monitoring Complete - All Metrics Healthy ==="
}

main "$@"
```

## Rollback Procedure

### Automatic Rollback

```yaml
rollback:
  name: Automated Rollback
  needs: deploy-production
  if: failure()
  runs-on: ubuntu-latest
  
  steps:
    - uses: actions/checkout@v4
    
    - name: Rollback to Blue
      run: |
        echo "Deployment failed, rolling back..."
        ./deployment/rollback/rollback.sh
    
    - name: Verify Blue health
      run: |
        ./deployment/health-checks/health-check.sh
    
    - name: Notify team
      uses: slackapi/slack-github-action@v1
      with:
        webhook: ${{ secrets.SLACK_WEBHOOK_URL }}
        payload: |
          {
            "text": "🚨 Automated Rollback Executed",
            "blocks": [
              {
                "type": "section",
                "text": {
                  "type": "mrkdwn",
                  "text": "*Rollback Details*\n\nDeployment failed and was automatically rolled back to previous version.\n\n*Repository:* ${{ github.repository }}\n*Commit:* ${{ github.sha }}\n*Status:* System stable on Blue environment"
                }
              }
            ]
          }
```

### Manual Rollback

```bash
#!/bin/bash
# deployment/rollback/rollback.sh

set -euo pipefail

log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $*"
}

rollback() {
    log "Rolling back to Blue environment..."
    
    # Switch all traffic to Blue
    ./deployment/blue-green/shift-traffic.sh 0
    
    # Stop Green environment
    docker-compose -f docker-compose.green.yml down
    
    log "Rollback complete"
}

verify_blue() {
    log "Verifying Blue environment health..."
    
    if ./deployment/health-checks/health-check.sh; then
        log "Blue environment is healthy"
        return 0
    else
        log "CRITICAL: Blue environment is unhealthy!"
        return 1
    fi
}

main() {
    log "=== Starting Rollback ==="
    
    rollback
    
    if ! verify_blue; then
        log "CRITICAL: Rollback failed - manual intervention required"
        exit 1
    fi
    
    log "=== Rollback Successful ==="
}

main "$@"
```

## Best Practices

### 1. Pre-Deployment
- ✅ Test thoroughly in staging
- ✅ Verify Blue is healthy
- ✅ Have rollback plan ready
- ✅ Schedule during low-traffic periods
- ✅ Notify team of deployment

### 2. During Deployment
- ✅ Monitor metrics continuously
- ✅ Use gradual traffic shifting
- ✅ Keep Blue running
- ✅ Have team on standby
- ✅ Document any issues

### 3. Post-Deployment
- ✅ Monitor for 24 hours
- ✅ Review metrics and logs
- ✅ Keep Blue for quick rollback
- ✅ Document lessons learned
- ✅ Update runbooks

### 4. Rollback Triggers
- ❌ Health checks failing
- ❌ Error rate > 5%
- ❌ Response time > 2s (p95)
- ❌ Critical bugs discovered
- ❌ Database migration issues

## Troubleshooting

### Issue: Health checks failing

**Symptoms:**
- Health endpoint returns 503
- Readiness check fails
- Services not responding

**Solutions:**
1. Check application logs
2. Verify database connectivity
3. Check resource usage
4. Verify configuration
5. Rollback if unresolvable

### Issue: High error rate after deployment

**Symptoms:**
- 5xx errors increasing
- Error rate > 5%
- User complaints

**Solutions:**
1. Check application logs
2. Verify API dependencies
3. Check database performance
4. Review recent code changes
5. Rollback immediately

### Issue: Slow response times

**Symptoms:**
- Response time > 2s
- Timeouts occurring
- Slow page loads

**Solutions:**
1. Check database queries
2. Verify cache hit rates
3. Check resource usage
4. Review recent optimizations
5. Consider rollback

### Issue: Traffic not shifting

**Symptoms:**
- Load balancer not updating
- Traffic still on Blue
- Configuration not applying

**Solutions:**
1. Verify LB configuration
2. Check DNS propagation
3. Reload load balancer
4. Verify network connectivity
5. Check firewall rules

## Deployment Checklist

### Pre-Deployment
- [ ] All tests passing
- [ ] Security scans complete
- [ ] Staging deployment successful
- [ ] Blue environment healthy
- [ ] Rollback plan documented
- [ ] Team notified
- [ ] Monitoring configured

### Deployment
- [ ] Green deployed successfully
- [ ] Health checks passing
- [ ] Smoke tests passing
- [ ] 10% traffic shifted
- [ ] Metrics monitored (5 min)
- [ ] 100% traffic shifted
- [ ] Final health checks passing

### Post-Deployment
- [ ] Monitoring active
- [ ] No errors detected
- [ ] Performance acceptable
- [ ] Blue kept for rollback
- [ ] Team notified of success
- [ ] Documentation updated

## Resources

- [Martin Fowler - Blue-Green Deployment](https://martinfowler.com/bliki/BlueGreenDeployment.html)
- [AWS Blue-Green Deployments](https://docs.aws.amazon.com/whitepapers/latest/blue-green-deployments/welcome.html)
- [Kubernetes Blue-Green](https://kubernetes.io/blog/2018/04/30/zero-downtime-deployment-kubernetes-jenkins/)
- [Health Check Patterns](https://microservices.io/patterns/observability/health-check-api.html)
