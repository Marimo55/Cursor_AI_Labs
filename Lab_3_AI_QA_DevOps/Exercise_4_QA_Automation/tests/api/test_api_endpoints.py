"""
API Tests for backend endpoints
"""
import pytest
import requests
import os
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/api")
TIMEOUT = int(os.getenv("API_TIMEOUT", "30"))


@pytest.mark.api
class TestAPIEndpoints:
    """Test cases for API endpoints"""
    
    @pytest.mark.smoke
    def test_health_check(self):
        """Test health check endpoint"""
        response = requests.get(f"{BASE_URL}/health", timeout=TIMEOUT)
        
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    def test_login_endpoint(self):
        """Test login API endpoint"""
        payload = {
            "username": "testuser",
            "password": "testpass123"
        }
        
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json=payload,
            timeout=TIMEOUT
        )
        
        assert response.status_code == 200
        assert "token" in response.json()
    
    def test_login_with_invalid_credentials(self):
        """Test login with invalid credentials"""
        payload = {
            "username": "invalid",
            "password": "wrong"
        }
        
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json=payload,
            timeout=TIMEOUT
        )
        
        assert response.status_code == 401
        assert "error" in response.json()
    
    def test_get_user_profile(self):
        """Test get user profile endpoint"""
        login_payload = {
            "username": "testuser",
            "password": "testpass123"
        }
        login_response = requests.post(
            f"{BASE_URL}/auth/login",
            json=login_payload,
            timeout=TIMEOUT
        )
        token = login_response.json()["token"]
        
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(
            f"{BASE_URL}/user/profile",
            headers=headers,
            timeout=TIMEOUT
        )
        
        assert response.status_code == 200
        assert "username" in response.json()
    
    def test_unauthorized_access(self):
        """Test unauthorized access to protected endpoint"""
        response = requests.get(
            f"{BASE_URL}/user/profile",
            timeout=TIMEOUT
        )
        
        assert response.status_code == 401
    
    @pytest.mark.regression
    def test_get_users_list(self):
        """Test get users list endpoint"""
        login_payload = {
            "username": "testuser",
            "password": "testpass123"
        }
        login_response = requests.post(
            f"{BASE_URL}/auth/login",
            json=login_payload,
            timeout=TIMEOUT
        )
        token = login_response.json()["token"]
        
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(
            f"{BASE_URL}/users",
            headers=headers,
            timeout=TIMEOUT
        )
        
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_create_user(self):
        """Test create user endpoint"""
        payload = {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "newpass123"
        }
        
        response = requests.post(
            f"{BASE_URL}/users",
            json=payload,
            timeout=TIMEOUT
        )
        
        assert response.status_code in [200, 201]
        assert "id" in response.json()
    
    def test_update_user(self):
        """Test update user endpoint"""
        login_payload = {
            "username": "testuser",
            "password": "testpass123"
        }
        login_response = requests.post(
            f"{BASE_URL}/auth/login",
            json=login_payload,
            timeout=TIMEOUT
        )
        token = login_response.json()["token"]
        
        update_payload = {
            "email": "updated@example.com"
        }
        
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.put(
            f"{BASE_URL}/user/profile",
            json=update_payload,
            headers=headers,
            timeout=TIMEOUT
        )
        
        assert response.status_code == 200
    
    def test_delete_user(self):
        """Test delete user endpoint"""
        login_payload = {
            "username": "testuser",
            "password": "testpass123"
        }
        login_response = requests.post(
            f"{BASE_URL}/auth/login",
            json=login_payload,
            timeout=TIMEOUT
        )
        token = login_response.json()["token"]
        
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.delete(
            f"{BASE_URL}/users/999",
            headers=headers,
            timeout=TIMEOUT
        )
        
        assert response.status_code in [200, 204, 404]
    
    @pytest.mark.slow
    def test_response_time(self):
        """Test API response time"""
        import time
        
        start_time = time.time()
        response = requests.get(f"{BASE_URL}/health", timeout=TIMEOUT)
        end_time = time.time()
        
        response_time = (end_time - start_time) * 1000
        
        assert response.status_code == 200
        assert response_time < 500, f"Response time {response_time}ms exceeds 500ms"
