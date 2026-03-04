from app.extensions import db
from app.models import EmailOutbox


def send_email(recipient, subject, body):
    # Persist email notifications for testability and local development.
    item = EmailOutbox(recipient=recipient, subject=subject, body=body)
    db.session.add(item)
