import http from 'k6/http';
import { check, sleep } from 'k6';
import { Rate, Trend } from 'k6/metrics';

const BASE_URL = __ENV.BASE_URL || 'http://localhost:8000';

const errorRate = new Rate('errors');
const responseTime = new Trend('response_time');

export const options = {
  stages: [
    { duration: '30s', target: 10 },    // Normal load
    { duration: '10s', target: 500 },   // Spike to 500 users
    { duration: '1m', target: 500 },    // Stay at 500
    { duration: '10s', target: 10 },    // Drop back to normal
    { duration: '30s', target: 10 },    // Normal load
    { duration: '10s', target: 0 },     // Ramp down
  ],
  thresholds: {
    http_req_duration: ['p(95)<2000'],
    http_req_failed: ['rate<0.1'],
  },
};

export default function () {
  const response = http.get(`${BASE_URL}/api/health`);
  
  const success = check(response, {
    'status is 200': (r) => r.status === 200,
  });

  responseTime.add(response.timings.duration);
  errorRate.add(!success);

  sleep(1);
}
