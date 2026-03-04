#!/bin/bash
set -euo pipefail

# Health Check Script
# Comprehensive health checks for deployed services

# Configuration
API_URL="${API_URL:-http://localhost:3000}"
WORKER_URL="${WORKER_URL:-http://localhost:8000}"
TIMEOUT="${TIMEOUT:-5}"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

check_endpoint() {
    local name=$1
    local url=$2
    local expected_status=${3:-200}
    
    echo -n "Checking $name... "
    
    response=$(curl -s -o /dev/null -w "%{http_code}" --max-time "$TIMEOUT" "$url" 2>/dev/null || echo "000")
    
    if [ "$response" = "$expected_status" ]; then
        echo -e "${GREEN}✓ OK${NC} (HTTP $response)"
        return 0
    else
        echo -e "${RED}✗ FAILED${NC} (HTTP $response, expected $expected_status)"
        return 1
    fi
}

check_response_time() {
    local name=$1
    local url=$2
    local max_time=${3:-2000}  # milliseconds
    
    echo -n "Checking $name response time... "
    
    response_time=$(curl -s -o /dev/null -w "%{time_total}" --max-time "$TIMEOUT" "$url" 2>/dev/null || echo "999")
    response_time_ms=$(echo "$response_time * 1000" | bc | cut -d'.' -f1)
    
    if [ "$response_time_ms" -lt "$max_time" ]; then
        echo -e "${GREEN}✓ OK${NC} (${response_time_ms}ms)"
        return 0
    else
        echo -e "${YELLOW}⚠ SLOW${NC} (${response_time_ms}ms, max ${max_time}ms)"
        return 1
    fi
}

check_json_response() {
    local name=$1
    local url=$2
    local expected_field=$3
    
    echo -n "Checking $name JSON response... "
    
    response=$(curl -s --max-time "$TIMEOUT" "$url" 2>/dev/null || echo "{}")
    
    if echo "$response" | jq -e ".$expected_field" > /dev/null 2>&1; then
        echo -e "${GREEN}✓ OK${NC}"
        return 0
    else
        echo -e "${RED}✗ FAILED${NC} (missing field: $expected_field)"
        return 1
    fi
}

main() {
    echo "=== Health Check Report ==="
    echo "Timestamp: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo ""
    
    local failed=0
    
    # API Health Checks
    echo "API Service:"
    check_endpoint "Basic health" "$API_URL/health" || ((failed++))
    check_endpoint "Readiness" "$API_URL/health/ready" || ((failed++))
    check_endpoint "Liveness" "$API_URL/health/live" || ((failed++))
    check_response_time "API" "$API_URL/health" 2000 || ((failed++))
    check_json_response "Health status" "$API_URL/health" "status" || ((failed++))
    echo ""
    
    # Worker Health Checks
    echo "Worker Service:"
    check_endpoint "Worker health" "$WORKER_URL/health" || ((failed++))
    echo ""
    
    # Metrics
    echo "Metrics:"
    check_endpoint "Prometheus metrics" "$API_URL/metrics" || ((failed++))
    echo ""
    
    # Summary
    echo "=== Summary ==="
    if [ $failed -eq 0 ]; then
        echo -e "${GREEN}All health checks passed ✓${NC}"
        exit 0
    else
        echo -e "${RED}$failed health check(s) failed ✗${NC}"
        exit 1
    fi
}

main "$@"
