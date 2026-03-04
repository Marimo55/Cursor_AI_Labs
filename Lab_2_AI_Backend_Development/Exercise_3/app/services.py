from datetime import timedelta

from flask import jsonify
from sqlalchemy import func

from app.email_service import send_email
from app.errors import ForbiddenError, NotFoundError, ValidationError
from app.extensions import db
from app.models import (
    AssignmentHistory,
    Ticket,
    TicketHistory,
    User,
    TICKET_STATUSES,
)
from app.utils import now_utc

STATUS_TRANSITIONS = {
    "open": {"assigned", "closed"},
    "assigned": {"in_progress", "closed"},
    "in_progress": {"waiting", "resolved", "closed"},
    "waiting": {"in_progress"},
    "resolved": {"closed", "reopened"},
    "closed": {"reopened"},
    "reopened": {"in_progress"},
}

OPEN_WORK_STATUSES = {"open", "assigned", "in_progress", "waiting", "reopened"}


def success(data=None, message="OK", status_code=200):
    payload = {"status": "success", "message": message, "data": data or {}}
    return jsonify(payload), status_code


def serialize_user(user):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "availability_status": user.availability_status,
        "expertise_areas": user.expertise_areas or [],
    }


def serialize_ticket(ticket):
    now = now_utc()
    return {
        "id": ticket.id,
        "ticket_number": ticket.ticket_number,
        "subject": ticket.subject,
        "description": ticket.description,
        "status": ticket.status,
        "priority": ticket.priority,
        "category": ticket.category,
        "customer_email": ticket.customer_email,
        "created_by_id": ticket.created_by_id,
        "assigned_to_id": ticket.assigned_to_id,
        "created_at": ticket.created_at.isoformat(),
        "updated_at": ticket.updated_at.isoformat(),
        "resolved_at": ticket.resolved_at.isoformat() if ticket.resolved_at else None,
        "closed_at": ticket.closed_at.isoformat() if ticket.closed_at else None,
        "first_response_due_at": ticket.first_response_due_at.isoformat(),
        "resolution_due_at": ticket.resolution_due_at.isoformat(),
        "sla_approaching": (
            ticket.resolution_due_at - timedelta(hours=1) <= now < ticket.resolution_due_at
            and ticket.status not in {"resolved", "closed"}
        ),
        "sla_missed": now > ticket.resolution_due_at and ticket.status not in {"resolved", "closed"},
    }


def serialize_comment(comment):
    return {
        "id": comment.id,
        "ticket_id": comment.ticket_id,
        "user_id": comment.user_id,
        "content": comment.content,
        "is_internal": comment.is_internal,
        "created_at": comment.created_at.isoformat(),
    }


def serialize_history(item):
    return {
        "id": item.id,
        "ticket_id": item.ticket_id,
        "action": item.action,
        "old_value": item.old_value,
        "new_value": item.new_value,
        "actor_id": item.actor_id,
        "note": item.note,
        "created_at": item.created_at.isoformat(),
    }


def can_view_ticket(user, ticket):
    if user.role == "admin":
        return True
    if user.role == "customer":
        return ticket.created_by_id == user.id
    if user.role == "agent":
        return ticket.assigned_to_id == user.id or ticket.assigned_to_id is None
    return False


def can_work_ticket(user, ticket):
    if user.role == "admin":
        return True
    if user.role == "customer":
        return ticket.created_by_id == user.id
    if user.role == "agent":
        return ticket.assigned_to_id == user.id
    return False


def get_ticket_or_404(ticket_id):
    ticket = Ticket.query.get(ticket_id)
    if not ticket:
        raise NotFoundError("Ticket not found")
    return ticket


def fetch_visible_ticket_or_forbidden(user, ticket_id, require_work=False):
    ticket = get_ticket_or_404(ticket_id)
    allowed = can_work_ticket(user, ticket) if require_work else can_view_ticket(user, ticket)
    if not allowed:
        raise ForbiddenError()
    return ticket


def log_history(ticket_id, action, actor_id, old_value=None, new_value=None, note=None):
    db.session.add(
        TicketHistory(
            ticket_id=ticket_id,
            action=action,
            old_value=old_value,
            new_value=new_value,
            actor_id=actor_id,
            note=note,
        )
    )


def assign_ticket(ticket, assignee, actor, note="manual"):
    old_assignee = str(ticket.assigned_to_id) if ticket.assigned_to_id else None
    ticket.assigned_to_id = assignee.id
    if ticket.status == "open":
        ticket.status = "assigned"

    db.session.add(
        AssignmentHistory(ticket_id=ticket.id, assigned_to_id=assignee.id, assigned_by_id=actor.id)
    )
    log_history(ticket.id, "assignment_changed", actor.id, old_value=old_assignee, new_value=str(assignee.id), note=note)

    send_email(
        assignee.email,
        f"Ticket assigned: {ticket.ticket_number}",
        f"You have been assigned ticket {ticket.ticket_number}.",
    )


def auto_assign(ticket, actor):
    base_query = User.query.filter_by(role="agent", availability_status="available")
    by_expertise = base_query.filter(User.expertise_areas.contains([ticket.category])).all()
    candidates = by_expertise or base_query.all()
    if not candidates:
        raise ValidationError("No available agents found", errors={"assigned_to_id": ["No eligible agent"]})

    selected = None
    selected_count = None
    for agent in candidates:
        open_count = (
            Ticket.query.filter(
                Ticket.assigned_to_id == agent.id,
                Ticket.status.in_(OPEN_WORK_STATUSES),
            ).count()
        )
        if selected is None or open_count < selected_count:
            selected = agent
            selected_count = open_count

    assign_ticket(ticket, selected, actor, note="auto")
    return selected


def validate_status_transition(ticket, next_status):
    if next_status not in TICKET_STATUSES:
        raise ValidationError(errors={"status": ["Invalid status"]})

    allowed = STATUS_TRANSITIONS.get(ticket.status, set())
    if next_status not in allowed:
        raise ValidationError(
            message="Invalid status transition",
            errors={"status": [f"Cannot move from {ticket.status} to {next_status}"]},
        )

    if ticket.status == "closed" and next_status == "reopened":
        if not ticket.closed_at:
            raise ValidationError(errors={"status": ["Closed timestamp missing"]})
        if now_utc() > ticket.closed_at + timedelta(days=7):
            raise ValidationError(errors={"status": ["Closed tickets can only be reopened within 7 days"]})


def update_status(ticket, next_status, actor):
    validate_status_transition(ticket, next_status)
    old = ticket.status
    ticket.status = next_status

    if next_status == "resolved":
        ticket.resolved_at = now_utc()
    if next_status == "closed":
        ticket.closed_at = now_utc()

    log_history(ticket.id, "status_changed", actor.id, old_value=old, new_value=next_status)

    recipients = {ticket.customer_email}
    if ticket.assigned_to:
        recipients.add(ticket.assigned_to.email)
    for r in recipients:
        send_email(r, f"Ticket status updated: {ticket.ticket_number}", f"Status: {old} -> {next_status}")


def update_priority(ticket, new_priority, actor, reason):
    from app.models import PRIORITIES

    if new_priority not in PRIORITIES:
        raise ValidationError(errors={"priority": ["Invalid priority"]})
    if actor.role not in {"agent", "admin"}:
        raise ForbiddenError()
    if not reason or not reason.strip():
        raise ValidationError(errors={"reason": ["Priority change reason is required"]})

    old = ticket.priority
    ticket.priority = new_priority
    ticket.first_response_due_at, ticket.resolution_due_at = Ticket.build_sla_dates(new_priority, ticket.created_at)

    log_history(ticket.id, "priority_changed", actor.id, old_value=old, new_value=new_priority, note=reason.strip())


def evaluate_sla_notifications(ticket):
    if ticket.status in {"resolved", "closed"}:
        return

    now = now_utc()
    recipients = set()
    if ticket.assigned_to:
        recipients.add(ticket.assigned_to.email)
    admins = User.query.filter_by(role="admin").all()
    for admin in admins:
        recipients.add(admin.email)

    if not recipients:
        return

    approaching_window = ticket.resolution_due_at - timedelta(hours=1)
    if approaching_window <= now < ticket.resolution_due_at and not ticket.sla_approaching_notified:
        for r in recipients:
            send_email(r, f"SLA approaching: {ticket.ticket_number}", "Resolution SLA deadline is approaching.")
        ticket.sla_approaching_notified = True

    if now >= ticket.resolution_due_at and not ticket.sla_missed_notified:
        for r in recipients:
            send_email(r, f"SLA missed: {ticket.ticket_number}", "Resolution SLA deadline has been missed.")
        ticket.sla_missed_notified = True


def next_ticket_sequence():
    count = db.session.query(func.count(Ticket.id)).scalar() or 0
    return count + 1
