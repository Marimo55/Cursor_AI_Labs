import pytest


class TestUserManagement:
    
    def test_get_all_users_as_admin(self, client, admin_token):
        response = client.get('/users', headers={
            'Authorization': f'Bearer {admin_token}'
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'users' in data
        assert 'total' in data
        assert isinstance(data['users'], list)
        assert data['total'] >= 1
    
    def test_get_all_users_as_regular_user(self, client, user_token):
        response = client.get('/users', headers={
            'Authorization': f'Bearer {user_token}'
        })
        
        assert response.status_code == 403
        assert 'Insufficient permissions' in response.get_json()['error']
    
    def test_get_user_by_id_as_admin(self, client, admin_token):
        response = client.get('/users/1', headers={
            'Authorization': f'Bearer {admin_token}'
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['id'] == 1
        assert 'email' in data
        assert 'password' not in data
    
    def test_get_own_user_profile(self, client, user_token):
        login_response = client.post('/auth/login', json={
            'email': 'user@test.com',
            'password': 'user12345'
        })
        user_id = login_response.get_json()['user']['id']
        
        response = client.get(f'/users/{user_id}', headers={
            'Authorization': f'Bearer {user_token}'
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['email'] == 'user@test.com'
    
    def test_get_other_user_profile_forbidden(self, client, user_token):
        response = client.get('/users/999', headers={
            'Authorization': f'Bearer {user_token}'
        })
        
        assert response.status_code in [403, 404]
    
    def test_get_nonexistent_user(self, client, admin_token):
        response = client.get('/users/9999', headers={
            'Authorization': f'Bearer {admin_token}'
        })
        
        assert response.status_code == 404
        assert 'User not found' in response.get_json()['error']
    
    def test_update_own_profile(self, client, user_token):
        login_response = client.post('/auth/login', json={
            'email': 'user@test.com',
            'password': 'user12345'
        })
        user_id = login_response.get_json()['user']['id']
        
        response = client.put(f'/users/{user_id}', 
            headers={'Authorization': f'Bearer {user_token}'},
            json={
                'name': 'Updated Name',
                'email': 'updated@test.com'
            })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['name'] == 'Updated Name'
        assert data['email'] == 'updated@test.com'
        assert 'updated_at' in data
    
    def test_update_user_as_admin(self, client, admin_token, user_token):
        login_response = client.post('/auth/login', json={
            'email': 'user@test.com',
            'password': 'user12345'
        })
        user_id = login_response.get_json()['user']['id']
        
        response = client.put(f'/users/{user_id}',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={'name': 'Admin Updated Name'})
        
        assert response.status_code == 200
        assert response.get_json()['name'] == 'Admin Updated Name'
    
    def test_update_other_user_forbidden(self, client, user_token):
        response = client.put('/users/999',
            headers={'Authorization': f'Bearer {user_token}'},
            json={'name': 'Hacker'})
        
        assert response.status_code in [403, 404]
    
    def test_update_user_invalid_email(self, client, admin_token):
        response = client.put('/users/1',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={'email': 'invalid-email'})
        
        assert response.status_code == 400
        assert 'Invalid email format' in response.get_json()['error']
    
    def test_update_user_duplicate_email(self, client, admin_token):
        client.post('/auth/register', json={
            'email': 'another@test.com',
            'password': 'password123',
            'name': 'Another User'
        })
        
        response = client.put('/users/1',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={'email': 'another@test.com'})
        
        assert response.status_code == 409
        assert 'already in use' in response.get_json()['error']
    
    def test_update_user_short_password(self, client, admin_token):
        response = client.put('/users/1',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={'password': 'short'})
        
        assert response.status_code == 400
        assert 'at least 8 characters' in response.get_json()['error']
    
    def test_update_nonexistent_user(self, client, admin_token):
        response = client.put('/users/9999',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={'name': 'Ghost'})
        
        assert response.status_code == 404
        assert 'User not found' in response.get_json()['error']
    
    def test_update_user_no_body(self, client, admin_token):
        response = client.put('/users/1',
            headers={'Authorization': f'Bearer {admin_token}', 'Content-Type': 'application/json'})
        
        assert response.status_code == 400
        assert 'Request body required' in response.get_json()['error']
    
    def test_delete_user_as_admin(self, client, admin_token):
        register_response = client.post('/auth/register', json={
            'email': 'todelete@test.com',
            'password': 'password123',
            'name': 'To Delete'
        })
        user_id = register_response.get_json()['id']
        
        response = client.delete(f'/users/{user_id}',
            headers={'Authorization': f'Bearer {admin_token}'})
        
        assert response.status_code == 204
        
        get_response = client.get(f'/users/{user_id}',
            headers={'Authorization': f'Bearer {admin_token}'})
        assert get_response.status_code == 404
    
    def test_delete_user_as_regular_user(self, client, user_token):
        response = client.delete('/users/1',
            headers={'Authorization': f'Bearer {user_token}'})
        
        assert response.status_code == 403
        assert 'Insufficient permissions' in response.get_json()['error']
    
    def test_delete_nonexistent_user(self, client, admin_token):
        response = client.delete('/users/9999',
            headers={'Authorization': f'Bearer {admin_token}'})
        
        assert response.status_code == 404
        assert 'User not found' in response.get_json()['error']
