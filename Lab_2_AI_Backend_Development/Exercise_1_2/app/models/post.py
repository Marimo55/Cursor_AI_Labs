"""Post model."""
from app.extensions import db


class Post(db.Model):
    """Blog post model."""
    __tablename__ = 'posts'
    __table_args__ = (
        db.Index('ix_posts_published_created_at', 'published', 'created_at'),
        db.Index('ix_posts_user_created_at', 'user_id', 'created_at'),
        db.Index('ix_posts_category_published_created_at', 'category_id', 'published', 'created_at'),
    )

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False, index=True)
    content = db.Column(db.Text, nullable=False)
    slug = db.Column(db.String(220), unique=True, nullable=False, index=True)
    published = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(db.DateTime, server_default=db.func.now(), onupdate=db.func.now())

    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True, index=True)

    comments = db.relationship('Comment', backref='post', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Post {self.title}>'
