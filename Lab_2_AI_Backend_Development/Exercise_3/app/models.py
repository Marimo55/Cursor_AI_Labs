from datetime import datetime, timedelta, timezone

from sqlalchemy import CheckConstraint, Enum, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.extensions import db


USER_ROLES = ("customer", "agent", "admin")
AVAILABILITY_STATUSES = ("available", "busy", "offline")
TICKET_STATUSES = (
    "open",
    "assigned",
    "in_progress",
    "waiting",
    "resolved",
    "closed",
    "reopened",
)
PRIORITIES = ("low", "medium", "high", "urgent")
CATEGORIES = ("technical", "billing", "general", "feature request")

SLA_RULES = {
    "urgent": {"response_hours": 2, "resolution_hours": 24},
    "high": {"response_hours": 4, "resolution_hours": 48},
    "medium": {"response_hours": 8, "resolution_hours": 120},
    "low": {"response_hours": 24, "resolution_hours": 240},
}


class TimestampMixin:
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class User(db.Model, TimestampMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), nullable=False, unique=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(Enum(*USER_ROLES, name="user_role"), nullable=False)
    availability_status = db.Column(
        Enum(*AVAILABILITY_STATUSES, name="availability_status"),
        nullable=False,
        default="available",
    )
    expertise_areas = db.Column(JSON, nullable=False, default=list)

    assigned_tickets = relationship("Ticket", back_populates="assigned_to", foreign_keys="Ticket.assigned_to_id")


class Ticket(db.Model, TimestampMixin):
    __tablename__ = "tickets"

    id = db.Column(db.Integer, primary_key=True)
    ticket_number = db.Column(db.String(32), nullable=False, unique=True, index=True)
    subject = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(Enum(*TICKET_STATUSES, name="ticket_status"), nullable=False, default="open")
    priority = db.Column(Enum(*PRIORITIES, name="priority"), nullable=False, default="medium")
    category = db.Column(db.String(40), nullable=False)
    customer_email = db.Column(db.String(255), nullable=False, index=True)

    created_by_id = db.Column(db.Integer, ForeignKey("users.id"), nullable=False)
    assigned_to_id = db.Column(db.Integer, ForeignKey("users.id"), nullable=True)

    resolved_at = db.Column(db.DateTime(timezone=True), nullable=True)
    closed_at = db.Column(db.DateTime(timezone=True), nullable=True)

    first_response_due_at = db.Column(db.DateTime(timezone=True), nullable=False)
    resolution_due_at = db.Column(db.DateTime(timezone=True), nullable=False)
    first_response_at = db.Column(db.DateTime(timezone=True), nullable=True)

    sla_approaching_notified = db.Column(db.Boolean, nullable=False, default=False)
    sla_missed_notified = db.Column(db.Boolean, nullable=False, default=False)

    created_by = relationship("User", foreign_keys=[created_by_id])
    assigned_to = relationship("User", back_populates="assigned_tickets", foreign_keys=[assigned_to_id])
    comments = relationship("Comment", back_populates="ticket", cascade="all, delete-orphan", lazy="dynamic")
    attachments = relationship("Attachment", back_populates="ticket", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("length(subject) >= 5 AND length(subject) <= 200", name="ticket_subject_length"),
        CheckConstraint("length(description) >= 20 AND length(description) <= 5000", name="ticket_description_length"),
    )

    @staticmethod
    def build_sla_dates(priority, created_at=None):
        now = created_at or datetime.now(timezone.utc)
        rule = SLA_RULES[priority]
        return (
            now + timedelta(hours=rule["response_hours"]),
            now + timedelta(hours=rule["resolution_hours"]),
        )


class Comment(db.Model, TimestampMixin):
    __tablename__ = "comments"

    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, ForeignKey("tickets.id"), nullable=False)
    user_id = db.Column(db.Integer, ForeignKey("users.id"), nullable=False)
    content = db.Column(db.Text, nullable=False)
    is_internal = db.Column(db.Boolean, nullable=False, default=False)

    ticket = relationship("Ticket", back_populates="comments")
    user = relationship("User")
    attachments = relationship("Attachment", back_populates="comment", cascade="all, delete-orphan")


class AssignmentHistory(db.Model):
    __tablename__ = "assignment_history"

    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, ForeignKey("tickets.id"), nullable=False)
    assigned_to_id = db.Column(db.Integer, ForeignKey("users.id"), nullable=False)
    assigned_by_id = db.Column(db.Integer, ForeignKey("users.id"), nullable=False)
    assigned_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)


class TicketHistory(db.Model):
    __tablename__ = "ticket_history"

    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, ForeignKey("tickets.id"), nullable=False)
    action = db.Column(db.String(80), nullable=False)
    old_value = db.Column(db.String(80), nullable=True)
    new_value = db.Column(db.String(80), nullable=True)
    actor_id = db.Column(db.Integer, ForeignKey("users.id"), nullable=False)
    note = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)


class Attachment(db.Model):
    __tablename__ = "attachments"

    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, ForeignKey("tickets.id"), nullable=False)
    comment_id = db.Column(db.Integer, ForeignKey("comments.id"), nullable=True)
    filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(400), nullable=False)
    file_size = db.Column(db.Integer, nullable=False)
    file_type = db.Column(db.String(64), nullable=False)
    uploaded_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    ticket = relationship("Ticket", back_populates="attachments")
    comment = relationship("Comment", back_populates="attachments")


class EmailOutbox(db.Model):
    __tablename__ = "email_outbox"

    id = db.Column(db.Integer, primary_key=True)
    recipient = db.Column(db.String(255), nullable=False)
    subject = db.Column(db.String(255), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
