"""Search API endpoints."""
from flask import request
from flask_restx import Namespace, Resource

from app.models import Post
from app.schemas.post import PostListSchema

ns = Namespace('search', description='Search operations')

PAGINATION_PER_PAGE = 20


@ns.route('')
class Search(Resource):
    @ns.doc('search_posts')
    @ns.param('q', 'Search keyword', required=True)
    @ns.param('page', 'Page number', type=int, default=1)
    @ns.response(200, 'Search results')
    @ns.response(400, 'Missing search query')
    def get(self):
        """Search posts by keyword."""
        keyword = request.args.get('q', '').strip()
        if not keyword:
            return {'message': 'Search query (q) is required'}, 400

        page = request.args.get('page', 1, type=int)
        page = max(1, page)

        search_filter = f'%{keyword}%'
        query = Post.query.filter(
            Post.published == True,
            (Post.title.ilike(search_filter) | Post.content.ilike(search_filter))
        ).order_by(Post.created_at.desc())

        pagination = query.paginate(page=page, per_page=PAGINATION_PER_PAGE, error_out=False)
        schema = PostListSchema(many=True)

        return {
            'posts': schema.dump(pagination.items),
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page,
            'per_page': PAGINATION_PER_PAGE,
            'keyword': keyword
        }, 200
