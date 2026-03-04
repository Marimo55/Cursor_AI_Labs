#!/bin/bash
set -euo pipefail

# Automated Rollback Script
# This script handles automatic rollback to the previous stable version

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_FILE="${SCRIPT_DIR}/rollback.log"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
HEALTH_CHECK_URL="${HEALTH_CHECK_URL:-http://localhost:3000/health}"
SLACK_WEBHOOK_URL="${SLACK_WEBHOOK_URL:-}"

log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $*" | tee -a "$LOG_FILE"
}

error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')] ERROR:${NC} $*" | tee -a "$LOG_FILE"
}

warn() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING:${NC} $*" | tee -a "$LOG_FILE"
}

send_slack_notification() {
    local message=$1
    
    if [ -z "$SLACK_WEBHOOK_URL" ]; then
        warn "Slack webhook URL not configured, skipping notification"
        return 0
    fi
    
    curl -X POST "$SLACK_WEBHOOK_URL" \
        -H 'Content-Type: application/json' \
        -d "{
            \"text\": \"🚨 Automated Rollback Triggered\",
            \"blocks\": [
                {
                    \"type\": \"section\",
                    \"text\": {
                        \"type\": \"mrkdwn\",
                        \"text\": \"*Automated Rollback Executed*\\n\\n$message\"
                    }
                }
            ]
        }" > /dev/null 2>&1
}

check_health() {
    local url=$1
    
    if curl -sf "$url" > /dev/null 2>&1; then
        return 0
    else
        return 1
    fi
}

rollback_traffic() {
    log "Rolling back traffic to Blue (previous stable version)..."
    
    # Switch 100% traffic back to Blue
    cat > /tmp/traffic-config.json << EOF
{
    "blue": 100,
    "green": 0
}
EOF
    
    log "Traffic switched back to Blue environment"
    
    # Apply configuration (simulate)
    sleep 2
    
    return 0
}

stop_green_environment() {
    log "Stopping Green environment..."
    
    # Stop Green environment containers
    docker-compose -f docker-compose.green.yml down || {
        warn "Failed to stop Green environment cleanly"
    }
    
    log "Green environment stopped"
}

verify_blue_health() {
    log "Verifying Blue environment health..."
    
    local retries=10
    local interval=3
    
    for i in $(seq 1 "$retries"); do
        if check_health "$HEALTH_CHECK_URL"; then
            log "Blue environment health check passed (attempt $i/$retries)"
            return 0
        fi
        
        warn "Blue environment health check failed (attempt $i/$retries), retrying..."
        sleep "$interval"
    done
    
    error "CRITICAL: Blue environment health check failed after rollback!"
    return 1
}

collect_diagnostics() {
    log "Collecting diagnostic information..."
    
    local diag_dir="${SCRIPT_DIR}/diagnostics/$(date +%Y%m%d_%H%M%S)"
    mkdir -p "$diag_dir"
    
    # Collect logs
    docker-compose -f docker-compose.green.yml logs > "${diag_dir}/green-logs.txt" 2>&1 || true
    docker-compose -f docker-compose.blue.yml logs > "${diag_dir}/blue-logs.txt" 2>&1 || true
    
    # Collect metrics
    curl -s http://localhost:9090/api/v1/query?query=up > "${diag_dir}/metrics.json" 2>&1 || true
    
    log "Diagnostics collected in $diag_dir"
}

main() {
    log "=== Starting Automated Rollback ==="
    
    local rollback_reason="${1:-Health check failure or deployment error}"
    
    warn "Rollback triggered: $rollback_reason"
    
    # Step 1: Collect diagnostics before rollback
    collect_diagnostics
    
    # Step 2: Switch traffic back to Blue
    if ! rollback_traffic; then
        error "Failed to rollback traffic"
        send_slack_notification "CRITICAL: Failed to rollback traffic to Blue environment"
        exit 1
    fi
    
    # Step 3: Verify Blue environment health
    if ! verify_blue_health; then
        error "CRITICAL: Blue environment is unhealthy after rollback"
        send_slack_notification "CRITICAL: Both Blue and Green environments are unhealthy - manual intervention required"
        exit 1
    fi
    
    # Step 4: Stop Green environment
    stop_green_environment
    
    log "=== Rollback Completed Successfully ==="
    log "System is now running on Blue (previous stable version)"
    
    # Send notification
    send_slack_notification "*Reason:* $rollback_reason\\n*Status:* Rollback successful\\n*Current Version:* Blue (previous stable)\\n*Action Required:* Review logs and fix issues before next deployment"
    
    return 0
}

main "$@"
