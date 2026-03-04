import pytest
import time


class TestPerformance:
    
    def test_health_check_response_time(self, client):
        start = time.time()
        response = client.get('/health')
        elapsed_ms = (time.time() - start) * 1000
        
        assert response.status_code == 200
        assert elapsed_ms < 500, f"Response time {elapsed_ms}ms exceeds 500ms threshold"
    
    def test_register_response_time(self, client):
        start = time.time()
        response = client.post('/auth/register', json={
            'email': 'perf@test.com',
            'password': 'password123',
            'name': 'Performance Test'
        })
        elapsed_ms = (time.time() - start) * 1000
        
        assert response.status_code == 201
        assert elapsed_ms < 500, f"Response time {elapsed_ms}ms exceeds 500ms threshold"
    
    def test_login_response_time(self, client):
        client.post('/auth/register', json={
            'email': 'login@test.com',
            'password': 'password123',
            'name': 'Login Test'
        })
        
        start = time.time()
        response = client.post('/auth/login', json={
            'email': 'login@test.com',
            'password': 'password123'
        })
        elapsed_ms = (time.time() - start) * 1000
        
        assert response.status_code == 200
        assert elapsed_ms < 500, f"Response time {elapsed_ms}ms exceeds 500ms threshold"
    
    def test_get_products_response_time(self, client, multiple_products):
        start = time.time()
        response = client.get('/products')
        elapsed_ms = (time.time() - start) * 1000
        
        assert response.status_code == 200
        assert elapsed_ms < 500, f"Response time {elapsed_ms}ms exceeds 500ms threshold"
    
    def test_get_product_by_id_response_time(self, client, sample_product):
        product_id = sample_product['id']
        
        start = time.time()
        response = client.get(f'/products/{product_id}')
        elapsed_ms = (time.time() - start) * 1000
        
        assert response.status_code == 200
        assert elapsed_ms < 500, f"Response time {elapsed_ms}ms exceeds 500ms threshold"
    
    def test_create_product_response_time(self, client, admin_token):
        start = time.time()
        response = client.post('/products',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'name': 'Performance Product',
                'price': 99.99,
                'stock': 10
            })
        elapsed_ms = (time.time() - start) * 1000
        
        assert response.status_code == 201
        assert elapsed_ms < 500, f"Response time {elapsed_ms}ms exceeds 500ms threshold"
    
    def test_update_product_response_time(self, client, admin_token, sample_product):
        product_id = sample_product['id']
        
        start = time.time()
        response = client.put(f'/products/{product_id}',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={'price': 149.99})
        elapsed_ms = (time.time() - start) * 1000
        
        assert response.status_code == 200
        assert elapsed_ms < 500, f"Response time {elapsed_ms}ms exceeds 500ms threshold"
    
    def test_delete_product_response_time(self, client, admin_token, sample_product):
        product_id = sample_product['id']
        
        start = time.time()
        response = client.delete(f'/products/{product_id}',
            headers={'Authorization': f'Bearer {admin_token}'})
        elapsed_ms = (time.time() - start) * 1000
        
        assert response.status_code == 204
        assert elapsed_ms < 500, f"Response time {elapsed_ms}ms exceeds 500ms threshold"
    
    def test_create_order_response_time(self, client, user_token, sample_product):
        product_id = sample_product['id']
        
        start = time.time()
        response = client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={
                'items': [{'product_id': product_id, 'quantity': 1}]
            })
        elapsed_ms = (time.time() - start) * 1000
        
        assert response.status_code == 201
        assert elapsed_ms < 500, f"Response time {elapsed_ms}ms exceeds 500ms threshold"
    
    def test_get_orders_response_time(self, client, user_token, sample_product):
        client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={'items': [{'product_id': sample_product['id'], 'quantity': 1}]})
        
        start = time.time()
        response = client.get('/orders',
            headers={'Authorization': f'Bearer {user_token}'})
        elapsed_ms = (time.time() - start) * 1000
        
        assert response.status_code == 200
        assert elapsed_ms < 500, f"Response time {elapsed_ms}ms exceeds 500ms threshold"
    
    def test_get_users_response_time(self, client, admin_token):
        start = time.time()
        response = client.get('/users',
            headers={'Authorization': f'Bearer {admin_token}'})
        elapsed_ms = (time.time() - start) * 1000
        
        assert response.status_code == 200
        assert elapsed_ms < 500, f"Response time {elapsed_ms}ms exceeds 500ms threshold"
    
    def test_update_user_response_time(self, client, admin_token):
        start = time.time()
        response = client.put('/users/1',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={'name': 'Updated Name'})
        elapsed_ms = (time.time() - start) * 1000
        
        assert response.status_code == 200
        assert elapsed_ms < 500, f"Response time {elapsed_ms}ms exceeds 500ms threshold"
    
    def test_concurrent_requests_performance(self, client, multiple_products):
        times = []
        
        for i in range(10):
            start = time.time()
            response = client.get('/products')
            elapsed_ms = (time.time() - start) * 1000
            times.append(elapsed_ms)
            assert response.status_code == 200
        
        avg_time = sum(times) / len(times)
        assert avg_time < 500, f"Average response time {avg_time}ms exceeds 500ms threshold"
    
    def test_filtered_query_performance(self, client, multiple_products):
        start = time.time()
        response = client.get('/products?category=electronics&min_price=50&max_price=1000')
        elapsed_ms = (time.time() - start) * 1000
        
        assert response.status_code == 200
        assert elapsed_ms < 500, f"Response time {elapsed_ms}ms exceeds 500ms threshold"
