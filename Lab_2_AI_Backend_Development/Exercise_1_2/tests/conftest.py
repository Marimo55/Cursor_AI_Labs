"""Pytest fixtures for Blog API tests."""
import pytest

from app import create_app
from app.extensions import db, cache


@pytest.fixture()
def app():
    """Create app configured for testing with an isolated in-memory DB."""
    application = create_app('testing')
    with application.app_context():
        db.create_all()
        cache.clear()
        yield application
        db.session.remove()
        db.drop_all()
        cache.clear()


@pytest.fixture()
def client(app):
    """Flask test client."""
    return app.test_client()


@pytest.fixture()
def auth_header(client):
    """Register a default user and return auth header."""
    payload = {
        'username': 'alice',
        'email': 'alice@example.com',
        'password': 'secret123'
    }
    response = client.post('/api/auth/register', json=payload)
    token = response.get_json()['access_token']
    return {'Authorization': f'Bearer {token}'}


@pytest.fixture()
def second_auth_header(client):
    """Register a second user and return auth header."""
    payload = {
        'username': 'bob',
        'email': 'bob@example.com',
        'password': 'secret123'
    }
    response = client.post('/api/auth/register', json=payload)
    token = response.get_json()['access_token']
    return {'Authorization': f'Bearer {token}'}
