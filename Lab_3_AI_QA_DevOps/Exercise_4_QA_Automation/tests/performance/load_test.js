import http from 'k6/http';
import { check, sleep } from 'k6';
import { Rate, Trend, Counter } from 'k6/metrics';

const BASE_URL = __ENV.BASE_URL || 'http://localhost:8000';

const errorRate = new Rate('errors');
const responseTime = new Trend('response_time');
const successfulRequests = new Counter('successful_requests');
const failedRequests = new Counter('failed_requests');

export const options = {
  stages: [
    { duration: '30s', target: 10 },   // Ramp up to 10 users
    { duration: '1m', target: 50 },    // Ramp up to 50 users
    { duration: '2m', target: 100 },   // Stay at 100 users
    { duration: '1m', target: 50 },    // Ramp down to 50 users
    { duration: '30s', target: 0 },    // Ramp down to 0 users
  ],
  thresholds: {
    http_req_duration: ['p(95)<500', 'p(99)<1000'],
    http_req_failed: ['rate<0.01'],
    errors: ['rate<0.01'],
    response_time: ['p(95)<500'],
  },
};

export default function () {
  const scenarios = [
    testHomePage,
    testLoginPage,
    testAPIHealthCheck,
    testAPILogin,
    testDashboard,
  ];

  const scenario = scenarios[Math.floor(Math.random() * scenarios.length)];
  scenario();

  sleep(1);
}

function testHomePage() {
  const response = http.get(`${BASE_URL}/`);
  
  const success = check(response, {
    'home page status is 200': (r) => r.status === 200,
    'home page response time < 500ms': (r) => r.timings.duration < 500,
  });

  recordMetrics(response, success);
}

function testLoginPage() {
  const response = http.get(`${BASE_URL}/login`);
  
  const success = check(response, {
    'login page status is 200': (r) => r.status === 200,
    'login page loads quickly': (r) => r.timings.duration < 500,
  });

  recordMetrics(response, success);
}

function testAPIHealthCheck() {
  const response = http.get(`${BASE_URL}/api/health`);
  
  const success = check(response, {
    'health check status is 200': (r) => r.status === 200,
    'health check response time < 200ms': (r) => r.timings.duration < 200,
    'health status is healthy': (r) => {
      try {
        return JSON.parse(r.body).status === 'healthy';
      } catch {
        return false;
      }
    },
  });

  recordMetrics(response, success);
}

function testAPILogin() {
  const payload = JSON.stringify({
    username: 'testuser',
    password: 'testpass123',
  });

  const params = {
    headers: {
      'Content-Type': 'application/json',
    },
  };

  const response = http.post(`${BASE_URL}/api/auth/login`, payload, params);
  
  const success = check(response, {
    'login API status is 200': (r) => r.status === 200,
    'login API response time < 500ms': (r) => r.timings.duration < 500,
    'login returns token': (r) => {
      try {
        return JSON.parse(r.body).token !== undefined;
      } catch {
        return false;
      }
    },
  });

  recordMetrics(response, success);
}

function testDashboard() {
  const loginPayload = JSON.stringify({
    username: 'testuser',
    password: 'testpass123',
  });

  const loginParams = {
    headers: {
      'Content-Type': 'application/json',
    },
  };

  const loginResponse = http.post(
    `${BASE_URL}/api/auth/login`,
    loginPayload,
    loginParams
  );

  if (loginResponse.status === 200) {
    const token = JSON.parse(loginResponse.body).token;

    const dashboardParams = {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    };

    const response = http.get(`${BASE_URL}/dashboard`, dashboardParams);
    
    const success = check(response, {
      'dashboard status is 200': (r) => r.status === 200,
      'dashboard loads quickly': (r) => r.timings.duration < 1000,
    });

    recordMetrics(response, success);
  } else {
    failedRequests.add(1);
    errorRate.add(1);
  }
}

function recordMetrics(response, success) {
  responseTime.add(response.timings.duration);
  
  if (success) {
    successfulRequests.add(1);
    errorRate.add(0);
  } else {
    failedRequests.add(1);
    errorRate.add(1);
  }
}

export function handleSummary(data) {
  return {
    'reports/k6-results.json': JSON.stringify(data),
    stdout: textSummary(data, { indent: ' ', enableColors: true }),
  };
}

function textSummary(data, options = {}) {
  const indent = options.indent || '';
  const enableColors = options.enableColors || false;

  let summary = `\n${indent}Test Summary\n${indent}============\n\n`;

  summary += `${indent}Total Requests: ${data.metrics.http_reqs.values.count}\n`;
  summary += `${indent}Failed Requests: ${data.metrics.http_req_failed.values.passes}\n`;
  summary += `${indent}Request Rate: ${data.metrics.http_reqs.values.rate.toFixed(2)}/s\n\n`;

  summary += `${indent}Response Times:\n`;
  summary += `${indent}  Min: ${data.metrics.http_req_duration.values.min.toFixed(2)}ms\n`;
  summary += `${indent}  Max: ${data.metrics.http_req_duration.values.max.toFixed(2)}ms\n`;
  summary += `${indent}  Avg: ${data.metrics.http_req_duration.values.avg.toFixed(2)}ms\n`;
  summary += `${indent}  P95: ${data.metrics.http_req_duration.values['p(95)'].toFixed(2)}ms\n`;
  summary += `${indent}  P99: ${data.metrics.http_req_duration.values['p(99)'].toFixed(2)}ms\n\n`;

  summary += `${indent}Error Rate: ${(data.metrics.errors.values.rate * 100).toFixed(2)}%\n`;

  return summary;
}
