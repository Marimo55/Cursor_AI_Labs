import pytest
import jwt
from datetime import datetime, timedelta


class TestAuthentication:
    
    def test_register_success(self, client):
        response = client.post('/auth/register', json={
            'email': 'newuser@test.com',
            'password': 'password123',
            'name': 'New User'
        })
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['email'] == 'newuser@test.com'
        assert data['name'] == 'New User'
        assert 'password' not in data
        assert 'id' in data
        assert 'created_at' in data
    
    def test_register_missing_fields(self, client):
        response = client.post('/auth/register', json={
            'email': 'test@test.com'
        })
        
        assert response.status_code == 400
        assert 'Missing required fields' in response.get_json()['error']
    
    def test_register_invalid_email(self, client):
        response = client.post('/auth/register', json={
            'email': 'invalid-email',
            'password': 'password123',
            'name': 'Test User'
        })
        
        assert response.status_code == 400
        assert 'Invalid email format' in response.get_json()['error']
    
    def test_register_short_password(self, client):
        response = client.post('/auth/register', json={
            'email': 'test@test.com',
            'password': 'short',
            'name': 'Test User'
        })
        
        assert response.status_code == 400
        assert 'at least 8 characters' in response.get_json()['error']
    
    def test_register_duplicate_email(self, client):
        client.post('/auth/register', json={
            'email': 'duplicate@test.com',
            'password': 'password123',
            'name': 'User One'
        })
        
        response = client.post('/auth/register', json={
            'email': 'duplicate@test.com',
            'password': 'password456',
            'name': 'User Two'
        })
        
        assert response.status_code == 409
        assert 'already registered' in response.get_json()['error']
    
    def test_register_no_body(self, client):
        response = client.post('/auth/register', 
            headers={'Content-Type': 'application/json'})
        
        assert response.status_code == 400
        assert 'Request body required' in response.get_json()['error']
    
    def test_login_success(self, client):
        client.post('/auth/register', json={
            'email': 'login@test.com',
            'password': 'password123',
            'name': 'Login User'
        })
        
        response = client.post('/auth/login', json={
            'email': 'login@test.com',
            'password': 'password123'
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'token' in data
        assert 'user' in data
        assert data['user']['email'] == 'login@test.com'
        assert 'password' not in data['user']
    
    def test_login_invalid_credentials(self, client):
        client.post('/auth/register', json={
            'email': 'test@test.com',
            'password': 'password123',
            'name': 'Test User'
        })
        
        response = client.post('/auth/login', json={
            'email': 'test@test.com',
            'password': 'wrongpassword'
        })
        
        assert response.status_code == 401
        assert 'Invalid credentials' in response.get_json()['error']
    
    def test_login_nonexistent_user(self, client):
        response = client.post('/auth/login', json={
            'email': 'nonexistent@test.com',
            'password': 'password123'
        })
        
        assert response.status_code == 401
        assert 'Invalid credentials' in response.get_json()['error']
    
    def test_login_missing_fields(self, client):
        response = client.post('/auth/login', json={
            'email': 'test@test.com'
        })
        
        assert response.status_code == 400
        assert 'Missing email or password' in response.get_json()['error']
    
    def test_token_contains_user_info(self, client, user_token):
        from api.server import app
        
        payload = jwt.decode(user_token, app.config['SECRET_KEY'], algorithms=['HS256'])
        
        assert 'user_id' in payload
        assert 'role' in payload
        assert 'exp' in payload
    
    def test_protected_endpoint_without_token(self, client):
        response = client.get('/users')
        
        assert response.status_code == 401
        assert 'Missing authorization token' in response.get_json()['error']
    
    def test_protected_endpoint_invalid_format(self, client):
        response = client.get('/users', headers={
            'Authorization': 'InvalidFormat token123'
        })
        
        assert response.status_code == 401
        assert 'Invalid authorization format' in response.get_json()['error']
    
    def test_protected_endpoint_invalid_token(self, client):
        response = client.get('/users', headers={
            'Authorization': 'Bearer invalid.token.here'
        })
        
        assert response.status_code == 401
        assert 'Invalid token' in response.get_json()['error']
    
    def test_expired_token(self, client):
        from api.server import app
        
        client.post('/auth/register', json={
            'email': 'expired@test.com',
            'password': 'password123',
            'name': 'Expired User'
        })
        
        expired_token = jwt.encode({
            'user_id': 1,
            'role': 'user',
            'exp': datetime.utcnow() - timedelta(hours=1)
        }, app.config['SECRET_KEY'], algorithm='HS256')
        
        response = client.get('/users/1', headers={
            'Authorization': f'Bearer {expired_token}'
        })
        
        assert response.status_code == 401
        assert 'Token expired' in response.get_json()['error']
