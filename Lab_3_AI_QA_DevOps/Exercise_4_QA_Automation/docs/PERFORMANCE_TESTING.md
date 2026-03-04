# Performance Testing Guide

Comprehensive guide to performance testing with k6.

## Overview

Performance testing ensures your application meets response time and throughput requirements under various load conditions.

## k6 Load Testing

k6 is a modern load testing tool that uses JavaScript for test scripts.

### Installation

```bash
# macOS
brew install k6

# Linux
sudo apt-key adv --keyserver hkp://keyserver.ubuntu.com:80 --recv-keys C5AD17C747E3415A3642D57D77C6C491D6AC1D69
echo "deb https://dl.k6.io/deb stable main" | sudo tee /etc/apt/sources.list.d/k6.list
sudo apt-get update
sudo apt-get install k6

# Windows
choco install k6
```

### Basic Test Structure

```javascript
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  vus: 10,        // Virtual users
  duration: '30s', // Test duration
};

export default function () {
  const response = http.get('http://localhost:8000');
  
  check(response, {
    'status is 200': (r) => r.status === 200,
    'response time < 500ms': (r) => r.timings.duration < 500,
  });
  
  sleep(1);
}
```

## Test Scenarios

### 1. Smoke Test

Minimal load to verify system works:

```javascript
export const options = {
  vus: 1,
  duration: '1m',
};
```

**Purpose**: Verify basic functionality

### 2. Load Test

Normal expected load:

```javascript
export const options = {
  stages: [
    { duration: '30s', target: 10 },   // Ramp up
    { duration: '1m', target: 50 },    // Stay at load
    { duration: '30s', target: 0 },    // Ramp down
  ],
};
```

**Purpose**: Verify performance under normal conditions

### 3. Stress Test

Push system to limits:

```javascript
export const options = {
  stages: [
    { duration: '1m', target: 100 },
    { duration: '2m', target: 200 },
    { duration: '1m', target: 0 },
  ],
};
```

**Purpose**: Find breaking point

### 4. Spike Test

Sudden traffic increase:

```javascript
export const options = {
  stages: [
    { duration: '10s', target: 500 },  // Sudden spike
    { duration: '1m', target: 500 },   // Sustain
    { duration: '10s', target: 0 },    // Drop
  ],
};
```

**Purpose**: Test system resilience

### 5. Soak Test

Extended duration:

```javascript
export const options = {
  vus: 50,
  duration: '4h',
};
```

**Purpose**: Find memory leaks and degradation

## Running Tests

### Basic Execution

```bash
# Run test
k6 run tests/performance/load_test.js

# With custom VUs and duration
k6 run --vus 100 --duration 5m tests/performance/load_test.js

# With environment variables
k6 run -e BASE_URL=http://example.com tests/performance/load_test.js
```

### Output Options

```bash
# JSON output
k6 run --out json=results.json tests/performance/load_test.js

# InfluxDB output
k6 run --out influxdb=http://localhost:8086/k6 tests/performance/load_test.js

# Multiple outputs
k6 run --out json=results.json --out influxdb=http://localhost:8086/k6 tests/performance/load_test.js
```

## Metrics

### Built-in Metrics

k6 automatically collects:

- **http_reqs**: Total HTTP requests
- **http_req_duration**: Request duration
- **http_req_failed**: Failed requests
- **http_req_blocked**: Time blocked
- **http_req_connecting**: Connection time
- **http_req_sending**: Time sending data
- **http_req_waiting**: Time waiting for response
- **http_req_receiving**: Time receiving data
- **vus**: Virtual users
- **iterations**: Iterations completed

### Custom Metrics

```javascript
import { Counter, Trend, Rate, Gauge } from 'k6/metrics';

const errorRate = new Rate('errors');
const responseTime = new Trend('response_time');
const successfulRequests = new Counter('successful_requests');
const activeUsers = new Gauge('active_users');

export default function () {
  const response = http.get('http://localhost:8000');
  
  responseTime.add(response.timings.duration);
  
  if (response.status === 200) {
    successfulRequests.add(1);
    errorRate.add(0);
  } else {
    errorRate.add(1);
  }
  
  activeUsers.add(1);
}
```

## Thresholds

Define performance requirements:

```javascript
export const options = {
  thresholds: {
    // 95% of requests must complete within 500ms
    http_req_duration: ['p(95)<500'],
    
    // 99% of requests must complete within 1000ms
    'http_req_duration': ['p(99)<1000'],
    
    // Error rate must be below 1%
    http_req_failed: ['rate<0.01'],
    
    // Custom metric threshold
    errors: ['rate<0.01'],
  },
};
```

**Threshold Operators:**
- `<`: Less than
- `>`: Greater than
- `<=`: Less than or equal
- `>=`: Greater than or equal
- `==`: Equal
- `!=`: Not equal

## Checks

Validate responses:

```javascript
import { check } from 'k6';

export default function () {
  const response = http.get('http://localhost:8000/api/users');
  
  check(response, {
    'status is 200': (r) => r.status === 200,
    'response time < 500ms': (r) => r.timings.duration < 500,
    'has users': (r) => {
      const body = JSON.parse(r.body);
      return body.length > 0;
    },
    'content type is JSON': (r) => 
      r.headers['Content-Type'] === 'application/json',
  });
}
```

## Advanced Scenarios

### Authentication

```javascript
function login() {
  const response = http.post('http://localhost:8000/api/auth/login', 
    JSON.stringify({
      username: 'testuser',
      password: 'testpass123',
    }),
    {
      headers: { 'Content-Type': 'application/json' },
    }
  );
  
  return JSON.parse(response.body).token;
}

export default function () {
  const token = login();
  
  const response = http.get('http://localhost:8000/api/protected', {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
  
  check(response, {
    'authenticated request successful': (r) => r.status === 200,
  });
}
```

### Multiple Scenarios

```javascript
export const options = {
  scenarios: {
    smoke: {
      executor: 'constant-vus',
      vus: 1,
      duration: '1m',
    },
    load: {
      executor: 'ramping-vus',
      startVUs: 0,
      stages: [
        { duration: '30s', target: 50 },
        { duration: '1m', target: 50 },
        { duration: '30s', target: 0 },
      ],
      startTime: '1m',
    },
  },
};
```

### Data Parameterization

```javascript
import { SharedArray } from 'k6/data';

const users = new SharedArray('users', function () {
  return JSON.parse(open('./users.json'));
});

export default function () {
  const user = users[Math.floor(Math.random() * users.length)];
  
  const response = http.post('http://localhost:8000/api/login',
    JSON.stringify(user),
    { headers: { 'Content-Type': 'application/json' } }
  );
}
```

## Analyzing Results

### Summary Statistics

k6 provides:

```
http_req_duration.............: avg=123.45ms min=45.67ms med=98.76ms max=543.21ms p(90)=234.56ms p(95)=345.67ms
http_req_failed...............: 0.12%   ✓ 12    ✗ 9988
http_reqs.....................: 10000   166.666667/s
```

**Key Metrics:**
- **avg**: Average response time
- **min**: Minimum response time
- **max**: Maximum response time
- **med**: Median response time
- **p(90)**: 90th percentile
- **p(95)**: 95th percentile
- **p(99)**: 99th percentile

### Interpreting Results

**Good Performance:**
- P95 < 500ms
- Error rate < 1%
- Stable response times
- No degradation over time

**Performance Issues:**
- High P95/P99 times
- Increasing error rate
- Response time degradation
- Memory leaks (soak test)

## Performance Optimization

### 1. Database Optimization

```python
# Bad - N+1 query problem
users = User.query.all()
for user in users:
    print(user.profile.name)  # Additional query per user

# Good - Eager loading
users = User.query.options(joinedload(User.profile)).all()
for user in users:
    print(user.profile.name)  # No additional queries
```

### 2. Caching

```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'redis'})

@app.route('/api/users')
@cache.cached(timeout=300)
def get_users():
    return jsonify(User.query.all())
```

### 3. Connection Pooling

```python
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=40
)
```

### 4. Async Processing

```python
from celery import Celery

celery = Celery('tasks', broker='redis://localhost:6379')

@celery.task
def process_data(data):
    # Long-running task
    pass

@app.route('/api/process', methods=['POST'])
def process():
    data = request.json
    process_data.delay(data)
    return jsonify({'status': 'processing'})
```

### 5. Response Compression

```python
from flask_compress import Compress

Compress(app)
```

### 6. CDN for Static Assets

```html
<!-- Bad -->
<script src="/static/js/app.js"></script>

<!-- Good -->
<script src="https://cdn.example.com/static/js/app.js"></script>
```

## Monitoring in Production

### Application Performance Monitoring (APM)

```python
# New Relic
import newrelic.agent
newrelic.agent.initialize('newrelic.ini')

# Datadog
from ddtrace import patch_all
patch_all()
```

### Custom Metrics

```python
from prometheus_client import Counter, Histogram

request_count = Counter('http_requests_total', 'Total HTTP requests')
request_duration = Histogram('http_request_duration_seconds', 'HTTP request duration')

@app.before_request
def before_request():
    g.start_time = time.time()

@app.after_request
def after_request(response):
    request_count.inc()
    duration = time.time() - g.start_time
    request_duration.observe(duration)
    return response
```

## Best Practices

### 1. Test Realistic Scenarios

```javascript
// Good - Realistic user behavior
export default function () {
  // Browse homepage
  http.get('http://localhost:8000/');
  sleep(2);
  
  // Search
  http.get('http://localhost:8000/search?q=test');
  sleep(3);
  
  // View product
  http.get('http://localhost:8000/product/123');
  sleep(5);
}
```

### 2. Use Appropriate Think Time

```javascript
// Simulate real user behavior
sleep(Math.random() * 3 + 1); // 1-4 seconds
```

### 3. Ramp Up Gradually

```javascript
// Good - Gradual ramp up
stages: [
  { duration: '1m', target: 50 },
  { duration: '3m', target: 100 },
]

// Bad - Instant spike
vus: 100,
duration: '5m',
```

### 4. Set Realistic Thresholds

```javascript
thresholds: {
  // Based on requirements
  'http_req_duration': ['p(95)<500'],
  'http_req_failed': ['rate<0.01'],
}
```

### 5. Test Different Endpoints

```javascript
const scenarios = [
  testHomePage,
  testSearch,
  testProductPage,
  testCheckout,
];

export default function () {
  const scenario = scenarios[Math.floor(Math.random() * scenarios.length)];
  scenario();
}
```

## Continuous Performance Testing

### CI/CD Integration

```yaml
# GitHub Actions
name: Performance Tests
on:
  schedule:
    - cron: '0 2 * * *'  # Daily at 2 AM

jobs:
  performance:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Install k6
        run: |
          sudo apt-key adv --keyserver hkp://keyserver.ubuntu.com:80 --recv-keys C5AD17C747E3415A3642D57D77C6C491D6AC1D69
          echo "deb https://dl.k6.io/deb stable main" | sudo tee /etc/apt/sources.list.d/k6.list
          sudo apt-get update
          sudo apt-get install k6
      - name: Run performance tests
        run: k6 run tests/performance/load_test.js
```

## Troubleshooting

### High Response Times

1. Check database queries
2. Review API calls
3. Analyze slow endpoints
4. Check resource usage

### High Error Rate

1. Review application logs
2. Check resource limits
3. Verify database connections
4. Check external dependencies

### Memory Issues

1. Run soak test
2. Monitor memory usage
3. Check for leaks
4. Review caching strategy

## Resources

- [k6 Documentation](https://k6.io/docs/)
- [Performance Testing Guide](https://k6.io/docs/testing-guides/)
- [k6 Examples](https://k6.io/docs/examples/)
- [Load Testing Best Practices](https://k6.io/blog/load-testing-best-practices/)
