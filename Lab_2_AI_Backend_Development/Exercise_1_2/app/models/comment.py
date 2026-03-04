"""Comment model."""
from app.extensions import db


class Comment(db.Model):
    """Comment model for post comments."""
    __tablename__ = 'comments'
    __table_args__ = (
        db.Index('ix_comments_post_created_at', 'post_id', 'created_at'),
        db.Index('ix_comments_user_post', 'user_id', 'post_id'),
    )

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    post_id = db.Column(db.Integer, db.ForeignKey('posts.id'), nullable=False, index=True)

    def __repr__(self):
        return f'<Comment {self.id}>'
