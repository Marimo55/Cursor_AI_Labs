"""Posts and comments API endpoints."""
from flask import request
from flask_restx import Namespace, Resource, fields
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app.extensions import db, cache
from app.models import Post, Comment, User, Category
from app.schemas.post import PostSchema, PostListSchema, PostCreateSchema, PostUpdateSchema
from app.schemas.comment import CommentSchema, CommentCreateSchema
from app.utils.helpers import slugify

ns = Namespace('posts', description='Post operations')

PAGINATION_PER_PAGE = 20
POST_LIST_VERSION_CACHE_KEY = 'posts:list:version'
POST_LIST_CACHE_KEY_PREFIX = 'posts:list'
POST_DETAIL_CACHE_KEY_PREFIX = 'posts:detail'

post_model = ns.model('Post', {
    'id': fields.Integer(description='Post ID'),
    'title': fields.String(required=True, description='Post title'),
    'content': fields.String(required=True, description='Post content'),
    'slug': fields.String(description='URL slug'),
    'published': fields.Boolean(description='Published status'),
    'category_id': fields.Integer(description='Category ID'),
    'created_at': fields.DateTime(description='Creation date'),
    'updated_at': fields.DateTime(description='Last update'),
})

post_create_model = ns.model('PostCreate', {
    'title': fields.String(required=True, description='Post title'),
    'content': fields.String(required=True, description='Post content'),
    'category_id': fields.Integer(description='Category ID'),
    'published': fields.Boolean(description='Published status', default=True),
})

comment_model = ns.model('Comment', {
    'id': fields.Integer(description='Comment ID'),
    'content': fields.String(required=True, description='Comment content'),
    'created_at': fields.DateTime(description='Creation date'),
})

comment_create_model = ns.model('CommentCreate', {
    'content': fields.String(required=True, description='Comment content'),
})


def get_post_or_404(post_id):
    """Get post by ID or return 404."""
    post = Post.query.get_or_404(post_id)
    return post


def _get_post_list_version():
    """Get post list cache version (used for key rotation invalidation)."""
    version = cache.get(POST_LIST_VERSION_CACHE_KEY)
    if version is None:
        version = 1
        cache.set(POST_LIST_VERSION_CACHE_KEY, version)
    return int(version)


def _bump_post_list_version():
    """Rotate list cache namespace to invalidate all list pages."""
    current_version = _get_post_list_version()
    cache.set(POST_LIST_VERSION_CACHE_KEY, current_version + 1)


def _post_list_cache_key(page):
    version = _get_post_list_version()
    return f'{POST_LIST_CACHE_KEY_PREFIX}:v{version}:page:{page}'


def _post_detail_cache_key(post_id):
    return f'{POST_DETAIL_CACHE_KEY_PREFIX}:{post_id}'


def invalidate_post_cache(post_id=None):
    """Invalidate list cache and optionally one post detail cache."""
    _bump_post_list_version()
    if post_id is not None:
        cache.delete(_post_detail_cache_key(post_id))


@ns.route('')
class PostList(Resource):
    @ns.doc('list_posts')
    @ns.param('page', 'Page number', type=int, default=1)
    @ns.response(200, 'List of posts')
    def get(self):
        """List all posts with pagination (20 per page)."""
        page = request.args.get('page', 1, type=int)
        page = max(1, page)
        cache_key = _post_list_cache_key(page)
        cached_payload = cache.get(cache_key)
        if cached_payload is not None:
            return cached_payload, 200

        pagination = Post.query.filter_by(published=True).order_by(Post.created_at.desc()).paginate(
            page=page, per_page=PAGINATION_PER_PAGE, error_out=False
        )
        schema = PostListSchema(many=True)
        payload = {
            'posts': schema.dump(pagination.items),
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page,
            'per_page': PAGINATION_PER_PAGE
        }
        cache.set(cache_key, payload)
        return payload, 200

    @ns.doc('create_post', security=['Bearer Auth'])
    @ns.expect(post_create_model)
    @ns.response(201, 'Post created')
    @ns.response(400, 'Validation error')
    @jwt_required()
    def post(self):
        """Create a new post."""
        schema = PostCreateSchema()
        try:
            data = schema.load(request.get_json())
        except ValidationError as err:
            return {'message': 'Validation error', 'errors': err.messages}, 400

        user_id = int(get_jwt_identity())
        base_slug = slugify(data['title'])
        slug = base_slug
        counter = 1
        while Post.query.filter_by(slug=slug).first():
            slug = f'{base_slug}-{counter}'
            counter += 1

        post = Post(
            title=data['title'],
            content=data['content'],
            slug=slug,
            published=data.get('published', True),
            user_id=user_id,
            category_id=data.get('category_id')
        )
        db.session.add(post)
        db.session.commit()
        invalidate_post_cache(post.id)

        schema_out = PostSchema()
        return schema_out.dump(post), 201


@ns.route('/<int:post_id>')
@ns.param('post_id', 'Post ID')
class PostDetail(Resource):
    @ns.doc('get_post')
    @ns.response(200, 'Post details')
    @ns.response(404, 'Post not found')
    def get(self, post_id):
        """Get a single post by ID."""
        cache_key = _post_detail_cache_key(post_id)
        cached_payload = cache.get(cache_key)
        if cached_payload is not None:
            return cached_payload, 200

        post = get_post_or_404(post_id)
        schema = PostSchema()
        payload = schema.dump(post)
        cache.set(cache_key, payload)
        return payload, 200

    @ns.doc('update_post', security=['Bearer Auth'])
    @ns.expect(post_create_model)
    @ns.response(200, 'Post updated')
    @ns.response(403, 'Not authorized')
    @ns.response(404, 'Post not found')
    @jwt_required()
    def put(self, post_id):
        """Update a post."""
        post = get_post_or_404(post_id)
        user_id = int(get_jwt_identity())
        if post.user_id != user_id:
            return {'message': 'Not authorized to update this post'}, 403

        schema = PostUpdateSchema(partial=True)
        try:
            data = schema.load(request.get_json())
        except ValidationError as err:
            return {'message': 'Validation error', 'errors': err.messages}, 400

        for key, value in data.items():
            setattr(post, key, value)
        if 'title' in data:
            base_slug = slugify(data['title'])
            slug = base_slug
            counter = 1
            while Post.query.filter(Post.slug == slug, Post.id != post_id).first():
                slug = f'{base_slug}-{counter}'
                counter += 1
            post.slug = slug

        db.session.commit()
        invalidate_post_cache(post_id)
        schema_out = PostSchema()
        return schema_out.dump(post), 200

    @ns.doc('delete_post', security=['Bearer Auth'])
    @ns.response(204, 'Post deleted')
    @ns.response(403, 'Not authorized')
    @ns.response(404, 'Post not found')
    @jwt_required()
    def delete(self, post_id):
        """Delete a post."""
        post = get_post_or_404(post_id)
        user_id = int(get_jwt_identity())
        if post.user_id != user_id:
            return {'message': 'Not authorized to delete this post'}, 403

        db.session.delete(post)
        db.session.commit()
        invalidate_post_cache(post_id)
        return '', 204


@ns.route('/<int:post_id>/comments')
@ns.param('post_id', 'Post ID')
class PostComments(Resource):
    @ns.doc('list_comments')
    @ns.response(200, 'List of comments')
    @ns.response(404, 'Post not found')
    def get(self, post_id):
        """Get all comments for a post."""
        post = get_post_or_404(post_id)
        schema = CommentSchema(many=True)
        return {'comments': schema.dump(post.comments.order_by(Comment.created_at).all())}, 200

    @ns.doc('create_comment', security=['Bearer Auth'])
    @ns.expect(comment_create_model)
    @ns.response(201, 'Comment created')
    @ns.response(400, 'Validation error')
    @ns.response(404, 'Post not found')
    @jwt_required()
    def post(self, post_id):
        """Create a comment on a post."""
        post = get_post_or_404(post_id)
        schema = CommentCreateSchema()
        try:
            data = schema.load(request.get_json())
        except ValidationError as err:
            return {'message': 'Validation error', 'errors': err.messages}, 400

        user_id = int(get_jwt_identity())
        comment = Comment(
            content=data['content'],
            user_id=user_id,
            post_id=post_id
        )
        db.session.add(comment)
        db.session.commit()
        cache.delete(_post_detail_cache_key(post_id))

        schema_out = CommentSchema()
        return schema_out.dump(comment), 201


@ns.route('/<int:post_id>/comments/<int:comment_id>')
@ns.param('post_id', 'Post ID')
@ns.param('comment_id', 'Comment ID')
class CommentDetail(Resource):
    @ns.doc('delete_comment', security=['Bearer Auth'])
    @ns.response(204, 'Comment deleted')
    @ns.response(403, 'Not authorized')
    @ns.response(404, 'Comment not found')
    @jwt_required()
    def delete(self, post_id, comment_id):
        """Delete a comment."""
        comment = Comment.query.filter_by(id=comment_id, post_id=post_id).first_or_404()
        user_id = int(get_jwt_identity())
        if comment.user_id != user_id:
            return {'message': 'Not authorized to delete this comment'}, 403

        db.session.delete(comment)
        db.session.commit()
        cache.delete(_post_detail_cache_key(post_id))
        return '', 204
