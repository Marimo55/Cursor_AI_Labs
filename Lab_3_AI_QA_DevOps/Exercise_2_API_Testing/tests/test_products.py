import pytest


class TestProductCatalog:
    
    def test_get_all_products_public(self, client, multiple_products):
        response = client.get('/products')
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'products' in data
        assert 'total' in data
        assert data['total'] == 4
        assert len(data['products']) == 4
    
    def test_get_products_empty_catalog(self, client):
        response = client.get('/products')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['total'] == 0
        assert data['products'] == []
    
    def test_get_products_filter_by_category(self, client, multiple_products):
        response = client.get('/products?category=electronics')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['total'] == 2
        for product in data['products']:
            assert product['category'] == 'electronics'
    
    def test_get_products_filter_by_min_price(self, client, multiple_products):
        response = client.get('/products?min_price=200')
        
        assert response.status_code == 200
        data = response.get_json()
        for product in data['products']:
            assert product['price'] >= 200
    
    def test_get_products_filter_by_max_price(self, client, multiple_products):
        response = client.get('/products?max_price=100')
        
        assert response.status_code == 200
        data = response.get_json()
        for product in data['products']:
            assert product['price'] <= 100
    
    def test_get_products_filter_price_range(self, client, multiple_products):
        response = client.get('/products?min_price=100&max_price=500')
        
        assert response.status_code == 200
        data = response.get_json()
        for product in data['products']:
            assert 100 <= product['price'] <= 500
    
    def test_get_products_combined_filters(self, client, multiple_products):
        response = client.get('/products?category=electronics&max_price=50')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['total'] == 1
        assert data['products'][0]['name'] == 'Mouse'
    
    def test_get_product_by_id(self, client, sample_product):
        product_id = sample_product['id']
        response = client.get(f'/products/{product_id}')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['id'] == product_id
        assert data['name'] == 'Test Product'
        assert data['price'] == 99.99
    
    def test_get_nonexistent_product(self, client):
        response = client.get('/products/9999')
        
        assert response.status_code == 404
        assert 'Product not found' in response.get_json()['error']
    
    def test_create_product_as_admin(self, client, admin_token):
        response = client.post('/products',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'name': 'New Product',
                'description': 'Brand new product',
                'price': 149.99,
                'category': 'gadgets',
                'stock': 15
            })
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['name'] == 'New Product'
        assert data['price'] == 149.99
        assert data['stock'] == 15
        assert 'id' in data
        assert 'created_at' in data
    
    def test_create_product_minimal_fields(self, client, admin_token):
        response = client.post('/products',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'name': 'Minimal Product',
                'price': 9.99
            })
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['name'] == 'Minimal Product'
        assert data['price'] == 9.99
        assert data['stock'] == 0
        assert data['category'] == 'general'
    
    def test_create_product_as_regular_user(self, client, user_token):
        response = client.post('/products',
            headers={'Authorization': f'Bearer {user_token}'},
            json={
                'name': 'Unauthorized Product',
                'price': 99.99
            })
        
        assert response.status_code == 403
        assert 'Insufficient permissions' in response.get_json()['error']
    
    def test_create_product_without_auth(self, client):
        response = client.post('/products', json={
            'name': 'No Auth Product',
            'price': 99.99
        })
        
        assert response.status_code == 401
    
    def test_create_product_missing_required_fields(self, client, admin_token):
        response = client.post('/products',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={'name': 'Incomplete Product'})
        
        assert response.status_code == 400
        assert 'Missing required fields' in response.get_json()['error']
    
    def test_create_product_negative_price(self, client, admin_token):
        response = client.post('/products',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'name': 'Negative Price',
                'price': -10.00
            })
        
        assert response.status_code == 400
        assert 'non-negative' in response.get_json()['error']
    
    def test_create_product_invalid_price_type(self, client, admin_token):
        response = client.post('/products',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'name': 'Invalid Price',
                'price': 'expensive'
            })
        
        assert response.status_code == 400
    
    def test_create_product_negative_stock(self, client, admin_token):
        response = client.post('/products',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'name': 'Negative Stock',
                'price': 50.00,
                'stock': -5
            })
        
        assert response.status_code == 400
        assert 'non-negative' in response.get_json()['error']
    
    def test_create_product_no_body(self, client, admin_token):
        response = client.post('/products',
            headers={'Authorization': f'Bearer {admin_token}', 'Content-Type': 'application/json'})
        
        assert response.status_code == 400
        assert 'Request body required' in response.get_json()['error']
    
    def test_update_product_as_admin(self, client, admin_token, sample_product):
        product_id = sample_product['id']
        
        response = client.put(f'/products/{product_id}',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'name': 'Updated Product',
                'price': 129.99,
                'stock': 20
            })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['name'] == 'Updated Product'
        assert data['price'] == 129.99
        assert data['stock'] == 20
        assert 'updated_at' in data
    
    def test_update_product_partial(self, client, admin_token, sample_product):
        product_id = sample_product['id']
        
        response = client.put(f'/products/{product_id}',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={'price': 79.99})
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['price'] == 79.99
        assert data['name'] == 'Test Product'
    
    def test_update_product_as_regular_user(self, client, user_token, sample_product):
        product_id = sample_product['id']
        
        response = client.put(f'/products/{product_id}',
            headers={'Authorization': f'Bearer {user_token}'},
            json={'price': 1.00})
        
        assert response.status_code == 403
        assert 'Insufficient permissions' in response.get_json()['error']
    
    def test_update_nonexistent_product(self, client, admin_token):
        response = client.put('/products/9999',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={'price': 99.99})
        
        assert response.status_code == 404
        assert 'Product not found' in response.get_json()['error']
    
    def test_update_product_invalid_price(self, client, admin_token, sample_product):
        product_id = sample_product['id']
        
        response = client.put(f'/products/{product_id}',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={'price': -50})
        
        assert response.status_code == 400
        assert 'non-negative' in response.get_json()['error']
    
    def test_update_product_invalid_stock(self, client, admin_token, sample_product):
        product_id = sample_product['id']
        
        response = client.put(f'/products/{product_id}',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={'stock': -10})
        
        assert response.status_code == 400
        assert 'non-negative' in response.get_json()['error']
    
    def test_update_product_no_body(self, client, admin_token, sample_product):
        product_id = sample_product['id']
        
        response = client.put(f'/products/{product_id}',
            headers={'Authorization': f'Bearer {admin_token}', 'Content-Type': 'application/json'})
        
        assert response.status_code == 400
        assert 'Request body required' in response.get_json()['error']
    
    def test_delete_product_as_admin(self, client, admin_token, sample_product):
        product_id = sample_product['id']
        
        response = client.delete(f'/products/{product_id}',
            headers={'Authorization': f'Bearer {admin_token}'})
        
        assert response.status_code == 204
        
        get_response = client.get(f'/products/{product_id}')
        assert get_response.status_code == 404
    
    def test_delete_product_as_regular_user(self, client, user_token, sample_product):
        product_id = sample_product['id']
        
        response = client.delete(f'/products/{product_id}',
            headers={'Authorization': f'Bearer {user_token}'})
        
        assert response.status_code == 403
        assert 'Insufficient permissions' in response.get_json()['error']
    
    def test_delete_nonexistent_product(self, client, admin_token):
        response = client.delete('/products/9999',
            headers={'Authorization': f'Bearer {admin_token}'})
        
        assert response.status_code == 404
        assert 'Product not found' in response.get_json()['error']
