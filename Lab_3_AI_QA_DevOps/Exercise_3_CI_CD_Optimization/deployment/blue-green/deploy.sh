#!/bin/bash
set -euo pipefail

# Blue-Green Deployment Script
# This script manages blue-green deployments with health checks

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_FILE="${SCRIPT_DIR}/deployment.log"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
HEALTH_CHECK_URL="${HEALTH_CHECK_URL:-http://localhost:3000/health}"
HEALTH_CHECK_RETRIES="${HEALTH_CHECK_RETRIES:-10}"
HEALTH_CHECK_INTERVAL="${HEALTH_CHECK_INTERVAL:-5}"
TRAFFIC_SHIFT_PERCENTAGE="${TRAFFIC_SHIFT_PERCENTAGE:-10}"

log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $*" | tee -a "$LOG_FILE"
}

error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')] ERROR:${NC} $*" | tee -a "$LOG_FILE"
}

warn() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING:${NC} $*" | tee -a "$LOG_FILE"
}

check_health() {
    local url=$1
    local retries=$2
    local interval=$3
    
    log "Checking health at $url"
    
    for i in $(seq 1 "$retries"); do
        if curl -sf "$url" > /dev/null 2>&1; then
            log "Health check passed (attempt $i/$retries)"
            return 0
        fi
        
        warn "Health check failed (attempt $i/$retries), retrying in ${interval}s..."
        sleep "$interval"
    done
    
    error "Health check failed after $retries attempts"
    return 1
}

deploy_green() {
    log "Starting Green environment deployment..."
    
    # Deploy new version to Green environment
    log "Deploying application to Green environment..."
    
    # Simulate deployment (replace with actual deployment commands)
    docker-compose -f docker-compose.green.yml up -d || {
        error "Failed to start Green environment"
        return 1
    }
    
    log "Green environment started successfully"
    
    # Wait for containers to be ready
    log "Waiting for Green environment to be ready..."
    sleep 10
    
    # Run health checks
    if ! check_health "$HEALTH_CHECK_URL" "$HEALTH_CHECK_RETRIES" "$HEALTH_CHECK_INTERVAL"; then
        error "Green environment health check failed"
        return 1
    fi
    
    log "Green environment is healthy and ready"
    return 0
}

shift_traffic() {
    local percentage=$1
    
    log "Shifting ${percentage}% of traffic to Green environment..."
    
    # Update load balancer configuration (replace with actual LB commands)
    # Example: nginx, HAProxy, or cloud provider LB
    
    cat > /tmp/traffic-config.json << EOF
{
    "blue": $((100 - percentage)),
    "green": ${percentage}
}
EOF
    
    log "Traffic distribution: Blue $((100 - percentage))%, Green ${percentage}%"
    
    # Apply configuration (simulate)
    sleep 2
    
    log "Traffic shifted successfully"
}

monitor_metrics() {
    local duration=$1
    
    log "Monitoring metrics for ${duration} seconds..."
    
    local start_time=$(date +%s)
    local end_time=$((start_time + duration))
    
    while [ $(date +%s) -lt $end_time ]; do
        # Check error rate
        ERROR_RATE=$(curl -s http://localhost:9090/api/v1/query?query=error_rate | jq -r '.data.result[0].value[1]' 2>/dev/null || echo "0")
        
        # Check response time (p95)
        RESPONSE_TIME=$(curl -s http://localhost:9090/api/v1/query?query=response_time_p95 | jq -r '.data.result[0].value[1]' 2>/dev/null || echo "0")
        
        log "Metrics - Error Rate: ${ERROR_RATE}%, Response Time (p95): ${RESPONSE_TIME}ms"
        
        # Check thresholds
        if (( $(echo "$ERROR_RATE > 5" | bc -l) )); then
            error "Error rate exceeded threshold: ${ERROR_RATE}%"
            return 1
        fi
        
        if (( $(echo "$RESPONSE_TIME > 2000" | bc -l) )); then
            error "Response time exceeded threshold: ${RESPONSE_TIME}ms"
            return 1
        fi
        
        sleep 10
    done
    
    log "Metrics monitoring completed - all metrics within acceptable range"
    return 0
}

complete_switch() {
    log "Completing traffic switch to Green environment..."
    
    shift_traffic 100
    
    # Run final health check
    if ! check_health "$HEALTH_CHECK_URL" 5 3; then
        error "Final health check failed"
        return 1
    fi
    
    log "Blue-Green deployment completed successfully"
    log "Green is now the active environment"
    log "Blue environment kept for potential rollback"
    
    return 0
}

main() {
    log "=== Starting Blue-Green Deployment ==="
    
    # Step 1: Deploy to Green
    if ! deploy_green; then
        error "Green deployment failed"
        exit 1
    fi
    
    # Step 2: Gradual traffic shift
    if ! shift_traffic "$TRAFFIC_SHIFT_PERCENTAGE"; then
        error "Traffic shift failed"
        exit 1
    fi
    
    # Step 3: Monitor metrics
    if ! monitor_metrics 300; then  # Monitor for 5 minutes
        error "Metrics monitoring failed - triggering rollback"
        "${SCRIPT_DIR}/../rollback/rollback.sh"
        exit 1
    fi
    
    # Step 4: Complete switch
    if ! complete_switch; then
        error "Final switch failed - triggering rollback"
        "${SCRIPT_DIR}/../rollback/rollback.sh"
        exit 1
    fi
    
    log "=== Blue-Green Deployment Successful ==="
}

main "$@"
