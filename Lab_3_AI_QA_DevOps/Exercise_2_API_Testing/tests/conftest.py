import pytest
import time
from api.server import app, reset_database


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        reset_database()
        yield client
        reset_database()


@pytest.fixture
def admin_token(client):
    client.post('/auth/register', json={
        'email': 'admin@test.com',
        'password': 'admin12345',
        'name': 'Admin User',
        'role': 'admin'
    })
    
    response = client.post('/auth/login', json={
        'email': 'admin@test.com',
        'password': 'admin12345'
    })
    
    return response.get_json()['token']


@pytest.fixture
def user_token(client):
    client.post('/auth/register', json={
        'email': 'user@test.com',
        'password': 'user12345',
        'name': 'Regular User',
        'role': 'user'
    })
    
    response = client.post('/auth/login', json={
        'email': 'user@test.com',
        'password': 'user12345'
    })
    
    return response.get_json()['token']


@pytest.fixture
def sample_product(client, admin_token):
    response = client.post('/products', 
        headers={'Authorization': f'Bearer {admin_token}'},
        json={
            'name': 'Test Product',
            'description': 'A test product',
            'price': 99.99,
            'category': 'electronics',
            'stock': 10
        })
    
    return response.get_json()


@pytest.fixture
def multiple_products(client, admin_token):
    products = []
    
    product_data = [
        {'name': 'Laptop', 'price': 999.99, 'category': 'electronics', 'stock': 5},
        {'name': 'Mouse', 'price': 29.99, 'category': 'electronics', 'stock': 20},
        {'name': 'Desk', 'price': 299.99, 'category': 'furniture', 'stock': 3},
        {'name': 'Chair', 'price': 199.99, 'category': 'furniture', 'stock': 8},
    ]
    
    for data in product_data:
        response = client.post('/products',
            headers={'Authorization': f'Bearer {admin_token}'},
            json=data)
        products.append(response.get_json())
    
    return products


def measure_response_time(func):
    start = time.time()
    result = func()
    elapsed = (time.time() - start) * 1000
    return result, elapsed
