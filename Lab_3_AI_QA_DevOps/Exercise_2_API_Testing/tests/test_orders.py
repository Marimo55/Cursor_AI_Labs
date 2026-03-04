import pytest


class TestOrderManagement:
    
    def test_create_order_success(self, client, user_token, sample_product):
        product_id = sample_product['id']
        
        response = client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={
                'items': [
                    {'product_id': product_id, 'quantity': 2}
                ]
            })
        
        assert response.status_code == 201
        data = response.get_json()
        assert 'id' in data
        assert data['status'] == 'pending'
        assert data['total'] == 199.98
        assert len(data['items']) == 1
        assert data['items'][0]['quantity'] == 2
        assert 'created_at' in data
    
    def test_create_order_multiple_items(self, client, user_token, multiple_products):
        response = client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={
                'items': [
                    {'product_id': 1, 'quantity': 1},
                    {'product_id': 2, 'quantity': 2}
                ]
            })
        
        assert response.status_code == 201
        data = response.get_json()
        assert len(data['items']) == 2
        expected_total = 999.99 + (29.99 * 2)
        assert abs(data['total'] - expected_total) < 0.01
    
    def test_create_order_reduces_stock(self, client, user_token, sample_product):
        product_id = sample_product['id']
        initial_stock = sample_product['stock']
        
        client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={
                'items': [{'product_id': product_id, 'quantity': 3}]
            })
        
        product_response = client.get(f'/products/{product_id}')
        updated_product = product_response.get_json()
        
        assert updated_product['stock'] == initial_stock - 3
    
    def test_create_order_without_auth(self, client, sample_product):
        response = client.post('/orders', json={
            'items': [{'product_id': sample_product['id'], 'quantity': 1}]
        })
        
        assert response.status_code == 401
    
    def test_create_order_empty_items(self, client, user_token):
        response = client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={'items': []})
        
        assert response.status_code == 400
        assert 'at least one item' in response.get_json()['error']
    
    def test_create_order_no_items_field(self, client, user_token):
        response = client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={})
        
        assert response.status_code == 400
        error_msg = response.get_json()['error']
        assert 'at least one item' in error_msg or 'Request body required' in error_msg
    
    def test_create_order_missing_product_id(self, client, user_token):
        response = client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={
                'items': [{'quantity': 2}]
            })
        
        assert response.status_code == 400
        assert 'product_id' in response.get_json()['error']
    
    def test_create_order_nonexistent_product(self, client, user_token):
        response = client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={
                'items': [{'product_id': 9999, 'quantity': 1}]
            })
        
        assert response.status_code == 404
        assert 'not found' in response.get_json()['error']
    
    def test_create_order_insufficient_stock(self, client, user_token, sample_product):
        product_id = sample_product['id']
        
        response = client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={
                'items': [{'product_id': product_id, 'quantity': 999}]
            })
        
        assert response.status_code == 400
        assert 'Insufficient stock' in response.get_json()['error']
    
    def test_create_order_invalid_quantity(self, client, user_token, sample_product):
        product_id = sample_product['id']
        
        response = client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={
                'items': [{'product_id': product_id, 'quantity': 0}]
            })
        
        assert response.status_code == 400
        assert 'positive integer' in response.get_json()['error']
    
    def test_create_order_negative_quantity(self, client, user_token, sample_product):
        product_id = sample_product['id']
        
        response = client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={
                'items': [{'product_id': product_id, 'quantity': -5}]
            })
        
        assert response.status_code == 400
        assert 'positive integer' in response.get_json()['error']
    
    def test_create_order_no_body(self, client, user_token):
        response = client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}', 'Content-Type': 'application/json'})
        
        assert response.status_code == 400
        assert 'Request body required' in response.get_json()['error']
    
    def test_get_all_orders_as_user(self, client, user_token, sample_product):
        client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={'items': [{'product_id': sample_product['id'], 'quantity': 1}]})
        
        response = client.get('/orders',
            headers={'Authorization': f'Bearer {user_token}'})
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'orders' in data
        assert 'total' in data
        assert data['total'] >= 1
    
    def test_get_all_orders_as_admin(self, client, admin_token, user_token, sample_product):
        client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={'items': [{'product_id': sample_product['id'], 'quantity': 1}]})
        
        response = client.get('/orders',
            headers={'Authorization': f'Bearer {admin_token}'})
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['total'] >= 1
    
    def test_get_orders_user_sees_only_own(self, client, user_token, admin_token, sample_product):
        client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={'items': [{'product_id': sample_product['id'], 'quantity': 1}]})
        
        client.post('/orders',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={'items': [{'product_id': sample_product['id'], 'quantity': 1}]})
        
        response = client.get('/orders',
            headers={'Authorization': f'Bearer {user_token}'})
        
        data = response.get_json()
        login_response = client.post('/auth/login', json={
            'email': 'user@test.com',
            'password': 'user12345'
        })
        user_id = login_response.get_json()['user']['id']
        
        for order in data['orders']:
            assert order['user_id'] == user_id
    
    def test_get_order_by_id(self, client, user_token, sample_product):
        create_response = client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={'items': [{'product_id': sample_product['id'], 'quantity': 1}]})
        
        order_id = create_response.get_json()['id']
        
        response = client.get(f'/orders/{order_id}',
            headers={'Authorization': f'Bearer {user_token}'})
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['id'] == order_id
    
    def test_get_order_nonexistent(self, client, user_token):
        response = client.get('/orders/9999',
            headers={'Authorization': f'Bearer {user_token}'})
        
        assert response.status_code == 404
        assert 'Order not found' in response.get_json()['error']
    
    def test_get_other_user_order_forbidden(self, client, user_token, admin_token, sample_product):
        create_response = client.post('/orders',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={'items': [{'product_id': sample_product['id'], 'quantity': 1}]})
        
        order_id = create_response.get_json()['id']
        
        response = client.get(f'/orders/{order_id}',
            headers={'Authorization': f'Bearer {user_token}'})
        
        assert response.status_code == 403
        assert 'Insufficient permissions' in response.get_json()['error']
    
    def test_get_other_user_order_as_admin(self, client, user_token, admin_token, sample_product):
        create_response = client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={'items': [{'product_id': sample_product['id'], 'quantity': 1}]})
        
        order_id = create_response.get_json()['id']
        
        response = client.get(f'/orders/{order_id}',
            headers={'Authorization': f'Bearer {admin_token}'})
        
        assert response.status_code == 200
    
    def test_update_order_status(self, client, user_token, sample_product):
        create_response = client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={'items': [{'product_id': sample_product['id'], 'quantity': 1}]})
        
        order_id = create_response.get_json()['id']
        
        response = client.put(f'/orders/{order_id}',
            headers={'Authorization': f'Bearer {user_token}'},
            json={'status': 'shipped'})
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'shipped'
        assert 'updated_at' in data
    
    def test_update_order_invalid_status(self, client, user_token, sample_product):
        create_response = client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={'items': [{'product_id': sample_product['id'], 'quantity': 1}]})
        
        order_id = create_response.get_json()['id']
        
        response = client.put(f'/orders/{order_id}',
            headers={'Authorization': f'Bearer {user_token}'},
            json={'status': 'invalid_status'})
        
        assert response.status_code == 400
        assert 'Invalid status' in response.get_json()['error']
    
    def test_update_other_user_order_forbidden(self, client, user_token, admin_token, sample_product):
        create_response = client.post('/orders',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={'items': [{'product_id': sample_product['id'], 'quantity': 1}]})
        
        order_id = create_response.get_json()['id']
        
        response = client.put(f'/orders/{order_id}',
            headers={'Authorization': f'Bearer {user_token}'},
            json={'status': 'delivered'})
        
        assert response.status_code == 403
        assert 'Insufficient permissions' in response.get_json()['error']
    
    def test_update_nonexistent_order(self, client, user_token):
        response = client.put('/orders/9999',
            headers={'Authorization': f'Bearer {user_token}'},
            json={'status': 'shipped'})
        
        assert response.status_code == 404
        assert 'Order not found' in response.get_json()['error']
    
    def test_update_order_no_body(self, client, user_token, sample_product):
        create_response = client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={'items': [{'product_id': sample_product['id'], 'quantity': 1}]})
        
        order_id = create_response.get_json()['id']
        
        response = client.put(f'/orders/{order_id}',
            headers={'Authorization': f'Bearer {user_token}', 'Content-Type': 'application/json'})
        
        assert response.status_code == 400
        assert 'Request body required' in response.get_json()['error']
    
    def test_delete_order_as_admin(self, client, admin_token, user_token, sample_product):
        create_response = client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={'items': [{'product_id': sample_product['id'], 'quantity': 1}]})
        
        order_id = create_response.get_json()['id']
        
        response = client.delete(f'/orders/{order_id}',
            headers={'Authorization': f'Bearer {admin_token}'})
        
        assert response.status_code == 204
        
        get_response = client.get(f'/orders/{order_id}',
            headers={'Authorization': f'Bearer {admin_token}'})
        assert get_response.status_code == 404
    
    def test_delete_order_as_regular_user(self, client, user_token, sample_product):
        create_response = client.post('/orders',
            headers={'Authorization': f'Bearer {user_token}'},
            json={'items': [{'product_id': sample_product['id'], 'quantity': 1}]})
        
        order_id = create_response.get_json()['id']
        
        response = client.delete(f'/orders/{order_id}',
            headers={'Authorization': f'Bearer {user_token}'})
        
        assert response.status_code == 403
        assert 'Insufficient permissions' in response.get_json()['error']
    
    def test_delete_nonexistent_order(self, client, admin_token):
        response = client.delete('/orders/9999',
            headers={'Authorization': f'Bearer {admin_token}'})
        
        assert response.status_code == 404
        assert 'Order not found' in response.get_json()['error']
