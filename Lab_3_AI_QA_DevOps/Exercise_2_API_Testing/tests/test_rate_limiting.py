import pytest
import time


class TestRateLimiting:
    
    def test_rate_limit_not_exceeded_normal_usage(self, client):
        for i in range(10):
            response = client.get('/health')
            assert response.status_code == 200
    
    def test_rate_limit_exceeded(self, client):
        for i in range(100):
            response = client.get('/health')
            if i < 99:
                assert response.status_code == 200
        
        response = client.get('/health')
        assert response.status_code == 429
        assert 'Rate limit exceeded' in response.get_json()['error']
    
    def test_rate_limit_applies_to_all_endpoints(self, client, admin_token):
        for i in range(50):
            client.get('/health')
        
        for i in range(50):
            client.get('/products')
        
        response = client.get('/users', headers={
            'Authorization': f'Bearer {admin_token}'
        })
        
        assert response.status_code == 429
    
    def test_rate_limit_per_ip(self, client):
        for i in range(101):
            response = client.get('/health')
        
        assert response.status_code == 429
    
    def test_rate_limit_window_resets(self, client):
        for i in range(100):
            client.get('/health')
        
        response = client.get('/health')
        assert response.status_code == 429
        
        time.sleep(61)
        
        response = client.get('/health')
        assert response.status_code == 200
