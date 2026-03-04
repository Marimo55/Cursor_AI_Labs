import io

import pytest

from app import create_app
from app.config import TestConfig
from app.extensions import db


@pytest.fixture()
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.drop_all()
        db.create_all()
    yield app


@pytest.fixture()
def client(app):
    return app.test_client()


def register_user(client, name, email, password, role, expertise_areas=None, availability_status="available"):
    payload = {
        "name": name,
        "email": email,
        "password": password,
        "role": role,
        "expertise_areas": expertise_areas or [],
        "availability_status": availability_status,
    }
    return client.post("/api/auth/register", json=payload)


def login_user(client, email, password):
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    data = res.get_json()["data"]
    return data["access_token"], data["user"]


@pytest.fixture()
def seed_users(client):
    register_user(client, "Admin", "admin@test.com", "pass1234", "admin")
    register_user(client, "Agent A", "agenta@test.com", "pass1234", "agent", ["technical", "billing"])
    register_user(client, "Agent B", "agentb@test.com", "pass1234", "agent", ["general"], availability_status="busy")
    register_user(client, "Customer", "customer@test.com", "pass1234", "customer")

    admin_token, admin = login_user(client, "admin@test.com", "pass1234")
    agent_token, agent = login_user(client, "agenta@test.com", "pass1234")
    customer_token, customer = login_user(client, "customer@test.com", "pass1234")

    return {
        "admin": {"token": admin_token, "user": admin},
        "agent": {"token": agent_token, "user": agent},
        "customer": {"token": customer_token, "user": customer},
    }


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def create_ticket(client, token, **kwargs):
    payload = {
        "subject": "Cannot login to account",
        "description": "I am unable to login to my account after resetting password.",
        "priority": "high",
        "category": "technical",
        "customer_email": "customer@test.com",
    }
    payload.update(kwargs)
    return client.post("/api/tickets", json=payload, headers=auth_header(token))


def make_pdf(name="file.pdf"):
    return (io.BytesIO(b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\n"), name)
