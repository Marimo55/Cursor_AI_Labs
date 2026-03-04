from flask import Blueprint, request
from flask_jwt_extended import create_access_token, jwt_required

from app.email_service import send_email
from app.errors import ConflictError, ForbiddenError, NotFoundError, ValidationError
from app.extensions import bcrypt, db, limiter
from app.models import CATEGORIES, Comment, Ticket, TicketHistory, User
from app.security import current_user, require_roles
from app.services import (
    auto_assign,
    evaluate_sla_notifications,
    fetch_visible_ticket_or_forbidden,
    get_ticket_or_404,
    log_history,
    next_ticket_sequence,
    serialize_comment,
    serialize_history,
    serialize_ticket,
    serialize_user,
    success,
    update_priority,
    update_status,
    assign_ticket,
)
from app.utils import generate_ticket_number, sanitize_html, save_attachments, validate_ticket_payload

api = Blueprint("api", __name__, url_prefix="/api")


@api.post("/auth/register")
@limiter.limit("100 per minute")
def register():
    data = request.get_json() or {}
    required = ["name", "email", "password", "role"]
    errors = {}
    for field in required:
        if not data.get(field):
            errors.setdefault(field, []).append(f"{field} is required")

    if data.get("role") not in {"customer", "agent", "admin"}:
        errors.setdefault("role", []).append("role must be one of: customer, agent, admin")

    if errors:
        raise ValidationError(errors=errors)

    existing = User.query.filter_by(email=data["email"].lower()).first()
    if existing:
        raise ConflictError("Email already registered")

    rounds = 12
    password_hash = bcrypt.generate_password_hash(data["password"], rounds).decode("utf-8")
    user = User(
        name=sanitize_html(data["name"]),
        email=data["email"].lower(),
        password_hash=password_hash,
        role=data["role"],
        availability_status=data.get("availability_status", "available"),
        expertise_areas=data.get("expertise_areas", []),
    )
    db.session.add(user)
    db.session.commit()
    return success({"user": serialize_user(user)}, message="Registered", status_code=201)


@api.post("/auth/login")
@limiter.limit("100 per minute")
def login():
    data = request.get_json() or {}
    email = (data.get("email") or "").lower()
    password = data.get("password") or ""

    user = User.query.filter_by(email=email).first()
    if not user or not bcrypt.check_password_hash(user.password_hash, password):
        raise ForbiddenError("Invalid credentials")

    token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    return success({"access_token": token, "user": serialize_user(user)}, message="Logged in")


@api.get("/auth/me")
@jwt_required()
def me():
    user = current_user()
    return success({"user": serialize_user(user)})


@api.post("/auth/logout")
@jwt_required()
def logout():
    return success(message="Logged out")


@api.post("/tickets")
@jwt_required()
def create_ticket():
    user = current_user()
    data = request.form.to_dict() if request.form else (request.get_json() or {})

    payload = {
        "subject": data.get("subject"),
        "description": data.get("description"),
        "priority": data.get("priority", "medium"),
        "category": data.get("category"),
        "customer_email": data.get("customer_email") or user.email,
    }
    payload = validate_ticket_payload(payload)

    seq = next_ticket_sequence()
    ticket_number = generate_ticket_number(seq)
    first_response_due, resolution_due = Ticket.build_sla_dates(payload["priority"])

    ticket = Ticket(
        ticket_number=ticket_number,
        subject=payload["subject"],
        description=payload["description"],
        status="open",
        priority=payload["priority"],
        category=payload["category"],
        customer_email=payload["customer_email"],
        created_by_id=user.id,
        first_response_due_at=first_response_due,
        resolution_due_at=resolution_due,
    )
    db.session.add(ticket)
    db.session.flush()

    files = request.files.getlist("attachments") if request.files else []
    save_attachments(ticket.id, None, files)

    log_history(ticket.id, "ticket_created", actor_id=user.id)
    send_email(ticket.customer_email, f"Ticket created: {ticket.ticket_number}", "Your ticket has been created.")

    db.session.commit()
    return success({"ticket": serialize_ticket(ticket)}, message="Ticket created", status_code=201)


@api.get("/tickets")
@jwt_required()
def list_tickets():
    user = current_user()
    query = Ticket.query

    if user.role == "customer":
        query = query.filter(Ticket.created_by_id == user.id)
    elif user.role == "agent":
        query = query.filter((Ticket.assigned_to_id == user.id) | (Ticket.assigned_to_id.is_(None)))

    status = request.args.get("status")
    if status:
        query = query.filter(Ticket.status == status)

    priority = request.args.get("priority")
    if priority:
        query = query.filter(Ticket.priority == priority)

    category = request.args.get("category")
    if category and category in CATEGORIES:
        query = query.filter(Ticket.category == category)

    customer_email = request.args.get("customer_email")
    if customer_email:
        query = query.filter(Ticket.customer_email == customer_email)

    q = request.args.get("q")
    if q:
        like = f"%{q}%"
        query = query.filter((Ticket.subject.ilike(like)) | (Ticket.description.ilike(like)))

    page = max(int(request.args.get("page", 1)), 1)
    per_page = min(max(int(request.args.get("per_page", 20)), 1), 100)

    pagination = query.order_by(Ticket.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    items = []
    for t in pagination.items:
        evaluate_sla_notifications(t)
        items.append(serialize_ticket(t))
    db.session.commit()

    return success(
        {
            "tickets": items,
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total": pagination.total,
            },
        }
    )


@api.get("/tickets/<int:ticket_id>")
@jwt_required()
def get_ticket(ticket_id):
    user = current_user()
    ticket = fetch_visible_ticket_or_forbidden(user, ticket_id)
    evaluate_sla_notifications(ticket)
    db.session.commit()
    return success({"ticket": serialize_ticket(ticket)})


@api.put("/tickets/<int:ticket_id>")
@jwt_required()
def update_ticket(ticket_id):
    user = current_user()
    ticket = fetch_visible_ticket_or_forbidden(user, ticket_id, require_work=False)

    data = request.get_json() or {}
    updatable = {}
    if "subject" in data:
        updatable["subject"] = data["subject"]
    if "description" in data:
        updatable["description"] = data["description"]
    if updatable:
        merged = {
            "subject": updatable.get("subject", ticket.subject),
            "description": updatable.get("description", ticket.description),
            "priority": ticket.priority,
            "category": ticket.category,
            "customer_email": ticket.customer_email,
        }
        validated = validate_ticket_payload(merged)
        ticket.subject = validated["subject"]
        ticket.description = validated["description"]
        log_history(ticket.id, "ticket_updated", actor_id=user.id)

    db.session.commit()
    return success({"ticket": serialize_ticket(ticket)}, message="Ticket updated")


@api.delete("/tickets/<int:ticket_id>")
@require_roles("admin")
def delete_ticket(ticket_id):
    ticket = get_ticket_or_404(ticket_id)
    db.session.delete(ticket)
    db.session.commit()
    return success(message="Ticket deleted")


@api.post("/tickets/<int:ticket_id>/assign")
@require_roles("admin")
def assign_ticket_endpoint(ticket_id):
    actor = current_user()
    ticket = get_ticket_or_404(ticket_id)
    data = request.get_json() or {}

    agent_id = data.get("agent_id")
    if agent_id:
        assignee = User.query.filter_by(id=agent_id, role="agent").first()
        if not assignee:
            raise ValidationError(errors={"agent_id": ["Agent not found"]})
        if assignee.availability_status != "available":
            raise ValidationError(errors={"agent_id": ["Agent is not available"]})
        assign_ticket(ticket, assignee, actor)
    else:
        assignee = auto_assign(ticket, actor)

    log_history(ticket.id, "ticket_assigned", actor.id, new_value=str(assignee.id))
    db.session.commit()
    return success({"ticket": serialize_ticket(ticket), "assigned_to": serialize_user(assignee)}, message="Ticket assigned")


@api.put("/tickets/<int:ticket_id>/status")
@jwt_required()
def update_ticket_status(ticket_id):
    actor = current_user()
    ticket = fetch_visible_ticket_or_forbidden(actor, ticket_id, require_work=True)

    data = request.get_json() or {}
    next_status = data.get("status")
    if not next_status:
        raise ValidationError(errors={"status": ["status is required"]})

    update_status(ticket, next_status, actor)
    db.session.commit()
    return success({"ticket": serialize_ticket(ticket)}, message="Status updated")


@api.put("/tickets/<int:ticket_id>/priority")
@jwt_required()
def update_ticket_priority(ticket_id):
    actor = current_user()
    ticket = fetch_visible_ticket_or_forbidden(actor, ticket_id, require_work=True)
    data = request.get_json() or {}

    update_priority(ticket, data.get("priority"), actor, data.get("reason"))
    db.session.commit()
    return success({"ticket": serialize_ticket(ticket)}, message="Priority updated")


@api.post("/tickets/<int:ticket_id>/comments")
@jwt_required()
def add_comment(ticket_id):
    actor = current_user()
    ticket = fetch_visible_ticket_or_forbidden(actor, ticket_id, require_work=(actor.role in {"agent", "customer"}))

    data = request.form.to_dict() if request.form else (request.get_json() or {})
    content = sanitize_html((data.get("content") or "").strip())
    if not content:
        raise ValidationError(errors={"content": ["Comment content is required"]})

    is_internal = str(data.get("is_internal", "false")).lower() == "true"
    if is_internal and actor.role not in {"agent", "admin"}:
        raise ForbiddenError("Customers cannot add internal comments")

    comment = Comment(ticket_id=ticket.id, user_id=actor.id, content=content, is_internal=is_internal)
    db.session.add(comment)
    db.session.flush()

    files = request.files.getlist("attachments") if request.files else []
    save_attachments(ticket.id, comment.id, files)

    log_history(ticket.id, "comment_added", actor.id, new_value=str(comment.id))

    recipients = set()
    if actor.role == "customer" and ticket.assigned_to:
        recipients.add(ticket.assigned_to.email)
    else:
        recipients.add(ticket.customer_email)
    for r in recipients:
        send_email(r, f"New comment on {ticket.ticket_number}", "A new comment was added.")

    if not ticket.first_response_at and actor.role in {"agent", "admin"}:
        ticket.first_response_at = ticket.first_response_at or comment.created_at

    db.session.commit()
    return success({"comment": serialize_comment(comment)}, message="Comment added", status_code=201)


@api.get("/tickets/<int:ticket_id>/comments")
@jwt_required()
def list_comments(ticket_id):
    actor = current_user()
    ticket = fetch_visible_ticket_or_forbidden(actor, ticket_id)

    query = Comment.query.filter_by(ticket_id=ticket.id).order_by(Comment.created_at.asc())
    if actor.role == "customer":
        query = query.filter(Comment.is_internal.is_(False))

    comments = [serialize_comment(c) for c in query.all()]
    return success({"comments": comments})


@api.get("/tickets/<int:ticket_id>/history")
@jwt_required()
def ticket_history(ticket_id):
    actor = current_user()
    fetch_visible_ticket_or_forbidden(actor, ticket_id)

    history = (
        TicketHistory.query.filter_by(ticket_id=ticket_id)
        .order_by(TicketHistory.created_at.asc())
        .all()
    )
    return success({"history": [serialize_history(i) for i in history]})


@api.get("/users")
@require_roles("admin")
def list_users():
    users = User.query.order_by(User.created_at.asc()).all()
    return success({"users": [serialize_user(u) for u in users]})


@api.get("/users/<int:user_id>")
@jwt_required()
def get_user(user_id):
    actor = current_user()
    if actor.role != "admin" and actor.id != user_id:
        raise ForbiddenError()

    user = User.query.get(user_id)
    if not user:
        raise NotFoundError("User not found")
    return success({"user": serialize_user(user)})


@api.put("/users/<int:user_id>")
@jwt_required()
def update_user(user_id):
    actor = current_user()
    if actor.role != "admin" and actor.id != user_id:
        raise ForbiddenError()

    user = User.query.get(user_id)
    if not user:
        raise NotFoundError("User not found")

    data = request.get_json() or {}

    if "name" in data:
        user.name = sanitize_html(data["name"])

    if actor.role == "admin":
        if "role" in data and data["role"] in {"customer", "agent", "admin"}:
            user.role = data["role"]
        if "availability_status" in data and data["availability_status"] in {"available", "busy", "offline"}:
            user.availability_status = data["availability_status"]
        if "expertise_areas" in data and isinstance(data["expertise_areas"], list):
            user.expertise_areas = data["expertise_areas"]

    db.session.commit()
    return success({"user": serialize_user(user)}, message="User updated")


@api.get("/agents")
@require_roles("admin", "agent")
def list_agents():
    users = User.query.filter_by(role="agent").order_by(User.created_at.asc()).all()
    return success({"agents": [serialize_user(u) for u in users]})


@api.get("/agents/<int:agent_id>/tickets")
@jwt_required()
def agent_tickets(agent_id):
    actor = current_user()
    if actor.role not in {"admin", "agent"}:
        raise ForbiddenError()
    if actor.role == "agent" and actor.id != agent_id:
        raise ForbiddenError()

    tickets = Ticket.query.filter_by(assigned_to_id=agent_id).order_by(Ticket.created_at.desc()).all()
    return success({"tickets": [serialize_ticket(t) for t in tickets]})


@api.put("/agents/<int:agent_id>/availability")
@jwt_required()
def update_availability(agent_id):
    actor = current_user()
    if actor.role not in {"admin", "agent"}:
        raise ForbiddenError()
    if actor.role == "agent" and actor.id != agent_id:
        raise ForbiddenError()

    user = User.query.filter_by(id=agent_id, role="agent").first()
    if not user:
        raise NotFoundError("Agent not found")

    data = request.get_json() or {}
    status = data.get("availability_status")
    if status not in {"available", "busy", "offline"}:
        raise ValidationError(errors={"availability_status": ["Invalid availability status"]})

    user.availability_status = status
    db.session.commit()
    return success({"agent": serialize_user(user)}, message="Availability updated")
