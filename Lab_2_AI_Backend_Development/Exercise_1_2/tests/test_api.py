"""API integration tests with cache behavior coverage."""
from app.extensions import db, cache
from app.models import User, Post
from app.api.posts import (
    POST_LIST_VERSION_CACHE_KEY,
    _post_list_cache_key,
    _post_detail_cache_key,
)


def _create_post(app, user_id, title='Post Title', content='Post body', published=True):
    with app.app_context():
        post = Post(
            title=title,
            content=content,
            slug=title.lower().replace(' ', '-'),
            published=published,
            user_id=user_id,
        )
        db.session.add(post)
        db.session.commit()
        return post.id


def _create_user(app, username='writer', email='writer@example.com'):
    with app.app_context():
        user = User(username=username, email=email)
        user.set_password('secret123')
        db.session.add(user)
        db.session.commit()
        return user.id


def test_register_success(client):
    response = client.post('/api/auth/register', json={
        'username': 'newuser',
        'email': 'newuser@example.com',
        'password': 'secret123',
    })
    assert response.status_code == 201
    payload = response.get_json()
    assert 'access_token' in payload
    assert payload['user']['username'] == 'newuser'


def test_register_duplicate_username_returns_409(client):
    payload = {'username': 'dupuser', 'email': 'dup1@example.com', 'password': 'secret123'}
    client.post('/api/auth/register', json=payload)
    response = client.post('/api/auth/register', json={
        'username': 'dupuser',
        'email': 'dup2@example.com',
        'password': 'secret123',
    })
    assert response.status_code == 409


def test_login_success(client, auth_header):
    response = client.post('/api/auth/login', json={
        'username': 'alice',
        'password': 'secret123',
    })
    assert response.status_code == 200
    assert 'access_token' in response.get_json()


def test_login_invalid_password_returns_401(client, auth_header):
    response = client.post('/api/auth/login', json={
        'username': 'alice',
        'password': 'wrong-password',
    })
    assert response.status_code == 401


def test_create_category_requires_auth(client):
    response = client.post('/api/categories', json={'name': 'Tech'})
    assert response.status_code == 401


def test_create_and_list_categories(client, auth_header):
    create_resp = client.post('/api/categories', headers=auth_header, json={'name': 'Tech'})
    assert create_resp.status_code == 201
    list_resp = client.get('/api/categories')
    assert list_resp.status_code == 200
    categories = list_resp.get_json()['categories']
    assert len(categories) == 1
    assert categories[0]['slug'] == 'tech'


def test_create_post_requires_auth(client):
    response = client.post('/api/posts', json={'title': 'A', 'content': 'B'})
    assert response.status_code == 401


def test_create_post_success(client, auth_header):
    response = client.post('/api/posts', headers=auth_header, json={
        'title': 'My First Post',
        'content': 'Hello world',
        'published': True,
    })
    assert response.status_code == 201
    payload = response.get_json()
    assert payload['slug'] == 'my-first-post'


def test_list_posts_uses_cache(client, auth_header, app):
    create_resp = client.post('/api/posts', headers=auth_header, json={
        'title': 'Cache me',
        'content': 'List cache body',
        'published': True,
    })
    assert create_resp.status_code == 201
    first_resp = client.get('/api/posts?page=1')
    assert first_resp.status_code == 200
    with app.app_context():
        cache_key = _post_list_cache_key(1)
        assert cache.get(cache_key) is not None


def test_list_cache_version_rotates_on_post_create(client, auth_header, app):
    client.get('/api/posts?page=1')
    with app.app_context():
        initial_version = cache.get(POST_LIST_VERSION_CACHE_KEY)
        old_key = _post_list_cache_key(1)
        assert cache.get(old_key) is not None

    create_resp = client.post('/api/posts', headers=auth_header, json={
        'title': 'Invalidate list cache',
        'content': 'body',
        'published': True,
    })
    assert create_resp.status_code == 201

    with app.app_context():
        bumped_version = cache.get(POST_LIST_VERSION_CACHE_KEY)
        assert bumped_version == initial_version + 1

    new_list_resp = client.get('/api/posts?page=1')
    assert new_list_resp.status_code == 200
    with app.app_context():
        new_key = _post_list_cache_key(1)
        assert new_key != old_key
        assert cache.get(new_key) is not None


def test_get_single_post_uses_cache(client, auth_header, app):
    create_resp = client.post('/api/posts', headers=auth_header, json={
        'title': 'Detail cache',
        'content': 'detail body',
        'published': True,
    })
    post_id = create_resp.get_json()['id']
    get_resp = client.get(f'/api/posts/{post_id}')
    assert get_resp.status_code == 200
    with app.app_context():
        assert cache.get(_post_detail_cache_key(post_id)) is not None


def test_update_post_invalidates_detail_cache(client, auth_header, app):
    create_resp = client.post('/api/posts', headers=auth_header, json={
        'title': 'Old Title',
        'content': 'Body',
        'published': True,
    })
    post_id = create_resp.get_json()['id']

    client.get(f'/api/posts/{post_id}')
    with app.app_context():
        assert cache.get(_post_detail_cache_key(post_id)) is not None

    update_resp = client.put(f'/api/posts/{post_id}', headers=auth_header, json={
        'title': 'Updated Title',
    })
    assert update_resp.status_code == 200
    assert update_resp.get_json()['slug'] == 'updated-title'

    with app.app_context():
        assert cache.get(_post_detail_cache_key(post_id)) is None


def test_update_post_by_other_user_returns_403(client, auth_header, second_auth_header):
    create_resp = client.post('/api/posts', headers=auth_header, json={
        'title': 'Owner post',
        'content': 'Protected body',
    })
    post_id = create_resp.get_json()['id']
    response = client.put(f'/api/posts/{post_id}', headers=second_auth_header, json={
        'title': 'Hacked',
    })
    assert response.status_code == 403


def test_delete_post_by_other_user_returns_403(client, auth_header, second_auth_header):
    create_resp = client.post('/api/posts', headers=auth_header, json={
        'title': 'Owner delete post',
        'content': 'Protected body',
    })
    post_id = create_resp.get_json()['id']
    response = client.delete(f'/api/posts/{post_id}', headers=second_auth_header)
    assert response.status_code == 403


def test_delete_post_success_returns_204(client, auth_header):
    create_resp = client.post('/api/posts', headers=auth_header, json={
        'title': 'Delete me',
        'content': 'To be deleted',
    })
    post_id = create_resp.get_json()['id']
    response = client.delete(f'/api/posts/{post_id}', headers=auth_header)
    assert response.status_code == 204


def test_comment_create_invalidates_post_detail_cache(client, auth_header, app):
    create_resp = client.post('/api/posts', headers=auth_header, json={
        'title': 'Comment cache',
        'content': 'body',
        'published': True,
    })
    post_id = create_resp.get_json()['id']

    client.get(f'/api/posts/{post_id}')
    with app.app_context():
        assert cache.get(_post_detail_cache_key(post_id)) is not None

    comment_resp = client.post(
        f'/api/posts/{post_id}/comments',
        headers=auth_header,
        json={'content': 'Nice post'},
    )
    assert comment_resp.status_code == 201

    with app.app_context():
        assert cache.get(_post_detail_cache_key(post_id)) is None


def test_comment_delete_by_other_user_returns_403(client, auth_header, second_auth_header):
    create_resp = client.post('/api/posts', headers=auth_header, json={
        'title': 'Comment ownership',
        'content': 'body',
    })
    post_id = create_resp.get_json()['id']

    comment_resp = client.post(
        f'/api/posts/{post_id}/comments',
        headers=auth_header,
        json={'content': 'Owner comment'},
    )
    comment_id = comment_resp.get_json()['id']

    delete_resp = client.delete(
        f'/api/posts/{post_id}/comments/{comment_id}',
        headers=second_auth_header,
    )
    assert delete_resp.status_code == 403


def test_search_requires_query_param(client):
    response = client.get('/api/search')
    assert response.status_code == 400


def test_search_returns_matching_posts(client, app):
    user_id = _create_user(app)
    _create_post(app, user_id=user_id, title='Python Tips', content='Flask testing guide')
    _create_post(app, user_id=user_id, title='Java Notes', content='Streams and lambdas')

    response = client.get('/api/search?q=python')
    assert response.status_code == 200
    payload = response.get_json()
    assert payload['total'] == 1
    assert payload['posts'][0]['title'] == 'Python Tips'
