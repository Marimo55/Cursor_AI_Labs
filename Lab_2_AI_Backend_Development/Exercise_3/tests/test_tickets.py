import io
import re
from datetime import timedelta

from app.extensions import db
from app.models import EmailOutbox, Ticket
from app.utils import now_utc
from conftest import auth_header, create_ticket


def test_create_ticket_success(seed_users, client):
    token = seed_users["customer"]["token"]
    res = create_ticket(client, token)
    assert res.status_code == 201
    data = res.get_json()["data"]["ticket"]
    assert data["status"] == "open"
    assert re.match(r"^TICK-\d{8}-\d{4}$", data["ticket_number"])


def test_create_ticket_validation_subject_short(seed_users, client):
    token = seed_users["customer"]["token"]
    res = create_ticket(client, token, subject="abcd")
    assert res.status_code == 400
    assert "subject" in res.get_json()["errors"]


def test_create_ticket_validation_description_short(seed_users, client):
    token = seed_users["customer"]["token"]
    res = create_ticket(client, token, description="too short")
    assert res.status_code == 400


def test_create_ticket_invalid_category(seed_users, client):
    token = seed_users["customer"]["token"]
    res = create_ticket(client, token, category="other")
    assert res.status_code == 400


def test_create_ticket_invalid_priority(seed_users, client):
    token = seed_users["customer"]["token"]
    res = create_ticket(client, token, priority="critical")
    assert res.status_code == 400


def test_create_ticket_invalid_email(seed_users, client):
    token = seed_users["customer"]["token"]
    res = create_ticket(client, token, customer_email="bad-email")
    assert res.status_code == 400


def test_create_ticket_with_attachment_success(seed_users, client):
    token = seed_users["customer"]["token"]
    data = {
        "subject": "Need billing copy",
        "description": "Please send me invoice copy for last month billing cycle.",
        "priority": "medium",
        "category": "billing",
        "customer_email": "customer@test.com",
        "attachments": (io.BytesIO(b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\n"), "invoice.pdf"),
    }
    res = client.post("/api/tickets", data=data, headers=auth_header(token), content_type="multipart/form-data")
    assert res.status_code == 201


def test_create_ticket_attachment_invalid_extension(seed_users, client):
    token = seed_users["customer"]["token"]
    data = {
        "subject": "Need billing copy",
        "description": "Please send me invoice copy for last month billing cycle.",
        "priority": "medium",
        "category": "billing",
        "customer_email": "customer@test.com",
        "attachments": (io.BytesIO(b"x" * 10), "bad.exe"),
    }
    res = client.post("/api/tickets", data=data, headers=auth_header(token), content_type="multipart/form-data")
    assert res.status_code == 400


def test_admin_manual_assign_changes_status(seed_users, client):
    customer = seed_users["customer"]["token"]
    admin = seed_users["admin"]["token"]
    agent_id = seed_users["agent"]["user"]["id"]

    t = create_ticket(client, customer).get_json()["data"]["ticket"]
    res = client.post(
        f"/api/tickets/{t['id']}/assign",
        json={"agent_id": agent_id},
        headers=auth_header(admin),
    )
    assert res.status_code == 200
    assert res.get_json()["data"]["ticket"]["status"] == "assigned"


def test_auto_assign_uses_available_agent(seed_users, client):
    customer = seed_users["customer"]["token"]
    admin = seed_users["admin"]["token"]

    t = create_ticket(client, customer, category="technical").get_json()["data"]["ticket"]
    res = client.post(f"/api/tickets/{t['id']}/assign", json={}, headers=auth_header(admin))
    assert res.status_code == 200
    assert res.get_json()["data"]["assigned_to"]["email"] == "agenta@test.com"


def test_non_admin_cannot_assign(seed_users, client):
    customer = seed_users["customer"]["token"]
    agent = seed_users["agent"]["token"]
    t = create_ticket(client, customer).get_json()["data"]["ticket"]

    res = client.post(f"/api/tickets/{t['id']}/assign", json={}, headers=auth_header(agent))
    assert res.status_code == 403


def test_status_valid_transition(seed_users, client):
    customer = seed_users["customer"]["token"]
    admin = seed_users["admin"]["token"]
    agent = seed_users["agent"]["token"]
    agent_id = seed_users["agent"]["user"]["id"]

    t = create_ticket(client, customer).get_json()["data"]["ticket"]
    client.post(f"/api/tickets/{t['id']}/assign", json={"agent_id": agent_id}, headers=auth_header(admin))

    res = client.put(f"/api/tickets/{t['id']}/status", json={"status": "in_progress"}, headers=auth_header(agent))
    assert res.status_code == 200
    assert res.get_json()["data"]["ticket"]["status"] == "in_progress"


def test_status_invalid_transition(seed_users, client):
    customer = seed_users["customer"]["token"]
    t = create_ticket(client, customer).get_json()["data"]["ticket"]
    res = client.put(f"/api/tickets/{t['id']}/status", json={"status": "resolved"}, headers=auth_header(customer))
    assert res.status_code == 400


def test_reopen_closed_ticket_after_window_fails(seed_users, client):
    customer = seed_users["customer"]["token"]
    admin = seed_users["admin"]["token"]
    agent = seed_users["agent"]["token"]
    agent_id = seed_users["agent"]["user"]["id"]

    t = create_ticket(client, customer).get_json()["data"]["ticket"]
    client.post(f"/api/tickets/{t['id']}/assign", json={"agent_id": agent_id}, headers=auth_header(admin))
    client.put(f"/api/tickets/{t['id']}/status", json={"status": "in_progress"}, headers=auth_header(agent))
    client.put(f"/api/tickets/{t['id']}/status", json={"status": "resolved"}, headers=auth_header(agent))
    client.put(f"/api/tickets/{t['id']}/status", json={"status": "closed"}, headers=auth_header(agent))

    with client.application.app_context():
        ticket = Ticket.query.get(t["id"])
        ticket.closed_at = now_utc() - timedelta(days=8)
        db.session.commit()

    res = client.put(f"/api/tickets/{t['id']}/status", json={"status": "reopened"}, headers=auth_header(agent))
    assert res.status_code == 400


def test_comment_internal_hidden_from_customer(seed_users, client):
    customer = seed_users["customer"]["token"]
    admin = seed_users["admin"]["token"]
    agent = seed_users["agent"]["token"]
    agent_id = seed_users["agent"]["user"]["id"]

    t = create_ticket(client, customer).get_json()["data"]["ticket"]
    client.post(f"/api/tickets/{t['id']}/assign", json={"agent_id": agent_id}, headers=auth_header(admin))
    client.post(
        f"/api/tickets/{t['id']}/comments",
        json={"content": "Internal investigation details", "is_internal": True},
        headers=auth_header(agent),
    )

    res_customer = client.get(f"/api/tickets/{t['id']}/comments", headers=auth_header(customer))
    assert res_customer.status_code == 200
    assert res_customer.get_json()["data"]["comments"] == []


def test_customer_cannot_add_internal_comment(seed_users, client):
    customer = seed_users["customer"]["token"]
    t = create_ticket(client, customer).get_json()["data"]["ticket"]
    res = client.post(
        f"/api/tickets/{t['id']}/comments",
        json={"content": "should not allow", "is_internal": True},
        headers=auth_header(customer),
    )
    assert res.status_code == 403


def test_priority_change_requires_reason(seed_users, client):
    customer = seed_users["customer"]["token"]
    admin = seed_users["admin"]["token"]
    agent = seed_users["agent"]["token"]
    agent_id = seed_users["agent"]["user"]["id"]

    t = create_ticket(client, customer).get_json()["data"]["ticket"]
    client.post(f"/api/tickets/{t['id']}/assign", json={"agent_id": agent_id}, headers=auth_header(admin))
    res = client.put(f"/api/tickets/{t['id']}/priority", json={"priority": "urgent"}, headers=auth_header(agent))
    assert res.status_code == 400


def test_customer_cannot_change_priority(seed_users, client):
    customer = seed_users["customer"]["token"]
    t = create_ticket(client, customer).get_json()["data"]["ticket"]
    res = client.put(
        f"/api/tickets/{t['id']}/priority",
        json={"priority": "urgent", "reason": "Need speed"},
        headers=auth_header(customer),
    )
    assert res.status_code == 403


def test_agent_can_change_priority_with_reason(seed_users, client):
    customer = seed_users["customer"]["token"]
    admin = seed_users["admin"]["token"]
    agent = seed_users["agent"]["token"]
    agent_id = seed_users["agent"]["user"]["id"]

    t = create_ticket(client, customer).get_json()["data"]["ticket"]
    client.post(f"/api/tickets/{t['id']}/assign", json={"agent_id": agent_id}, headers=auth_header(admin))
    res = client.put(
        f"/api/tickets/{t['id']}/priority",
        json={"priority": "urgent", "reason": "Customer production outage"},
        headers=auth_header(agent),
    )
    assert res.status_code == 200
    assert res.get_json()["data"]["ticket"]["priority"] == "urgent"


def test_rbac_customer_cannot_view_other_ticket(seed_users, client):
    # Create another customer and ticket owned by them.
    client.post(
        "/api/auth/register",
        json={"name": "Cust2", "email": "cust2@test.com", "password": "pass1234", "role": "customer"},
    )
    login_res = client.post("/api/auth/login", json={"email": "cust2@test.com", "password": "pass1234"}).get_json()
    token2 = login_res["data"]["access_token"]

    t = create_ticket(client, token2, customer_email="cust2@test.com").get_json()["data"]["ticket"]

    customer1 = seed_users["customer"]["token"]
    res = client.get(f"/api/tickets/{t['id']}", headers=auth_header(customer1))
    assert res.status_code == 403


def test_history_endpoint_returns_entries(seed_users, client):
    customer = seed_users["customer"]["token"]
    t = create_ticket(client, customer).get_json()["data"]["ticket"]
    client.post(
        f"/api/tickets/{t['id']}/comments",
        json={"content": "Customer follow-up question"},
        headers=auth_header(customer),
    )
    res = client.get(f"/api/tickets/{t['id']}/history", headers=auth_header(customer))
    assert res.status_code == 200
    assert len(res.get_json()["data"]["history"]) >= 2


def test_email_notifications_created(seed_users, client):
    customer = seed_users["customer"]["token"]
    create_ticket(client, customer)
    with client.application.app_context():
        count = EmailOutbox.query.count()
        assert count >= 1


def test_sla_missed_generates_notifications(seed_users, client):
    customer = seed_users["customer"]["token"]
    admin = seed_users["admin"]["token"]
    agent_id = seed_users["agent"]["user"]["id"]

    t = create_ticket(client, customer).get_json()["data"]["ticket"]
    client.post(f"/api/tickets/{t['id']}/assign", json={"agent_id": agent_id}, headers=auth_header(admin))

    with client.application.app_context():
        ticket = Ticket.query.get(t["id"])
        ticket.resolution_due_at = now_utc() - timedelta(minutes=10)
        db.session.commit()

    client.get(f"/api/tickets/{t['id']}", headers=auth_header(admin))

    with client.application.app_context():
        subjects = [x.subject for x in EmailOutbox.query.all()]
        assert any("SLA missed" in s for s in subjects)


def test_comments_ordered_chronologically(seed_users, client):
    customer = seed_users["customer"]["token"]
    t = create_ticket(client, customer).get_json()["data"]["ticket"]

    client.post(f"/api/tickets/{t['id']}/comments", json={"content": "First comment"}, headers=auth_header(customer))
    client.post(f"/api/tickets/{t['id']}/comments", json={"content": "Second comment"}, headers=auth_header(customer))

    res = client.get(f"/api/tickets/{t['id']}/comments", headers=auth_header(customer))
    comments = res.get_json()["data"]["comments"]
    assert comments[0]["content"] == "First comment"
    assert comments[1]["content"] == "Second comment"
