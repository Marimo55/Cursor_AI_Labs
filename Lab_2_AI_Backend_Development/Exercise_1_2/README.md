# Blogging Platform REST API

A Flask REST API for a blogging platform with user authentication, blog posts, comments, categories, and search.

## Features

- **User Authentication**: JWT-based register and login
- **Post CRUD**: Create, read, update, delete blog posts
- **Comment System**: Create, read, and delete comments on posts
- **Category Management**: List and manage post categories
- **Search**: Search posts by keyword with pagination
- **Pagination**: 20 posts per page for list and search endpoints
- **Swagger UI**: Interactive API documentation at `/api/docs`

## Tech Stack

- Flask
- SQLAlchemy (ORM)
- Marshmallow (serialization/validation)
- Flask-JWT-Extended (authentication)
- Flask-RESTX (API + Swagger)
- bcrypt (password hashing)

## Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start Redis (required for RedisCache)
redis-server

# Run the application
python run.py
```

The API will be available at `http://localhost:5000`

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login and get JWT tokens |
| GET | `/api/posts` | List posts (paginated) |
| POST | `/api/posts` | Create post (auth required) |
| GET | `/api/posts/<id>` | Get single post |
| PUT | `/api/posts/<id>` | Update post (auth required) |
| DELETE | `/api/posts/<id>` | Delete post (auth required) |
| POST | `/api/posts/<id>/comments` | Create comment (auth required) |
| GET | `/api/posts/<id>/comments` | List comments |
| DELETE | `/api/posts/<id>/comments/<comment_id>` | Delete comment (auth required) |
| DELETE | `/api/posts/<id>/comments/<comment_id>` | Delete comment (auth required) |
| GET | `/api/categories` | List categories |
| POST | `/api/categories` | Create category (auth required) |
| GET | `/api/search?q=keyword` | Search posts by keyword |

## Swagger Documentation

Visit `http://localhost:5000/api/docs` for interactive API documentation.

To test protected endpoints:
1. Register or login to get an access token
2. Click "Authorize" in Swagger UI
3. Enter `Bearer <your_access_token>`
4. Click Authorize

## Environment Variables

- `SECRET_KEY`: Flask secret key (default: dev key)
- `JWT_SECRET_KEY`: JWT signing key (default: dev key)
- `DATABASE_URL`: Database connection string (default: sqlite:///blog.db)
- `FLASK_ENV`: development or production
- `CACHE_TYPE`: `RedisCache` (default) or `SimpleCache` (useful for tests/local fallback)
- `REDIS_URL`: Redis connection string (default: redis://localhost:6379/0)
- `CACHE_DEFAULT_TIMEOUT`: Cache TTL in seconds (default: 120)

## Testing

```bash
pytest
```

## Performance Benchmark

Run before-vs-after benchmarks (no cache vs cache):

```bash
python scripts/perf_benchmark.py --requests 300 --concurrency 50 --posts 300
```

This generates `performance_report.md` with:
- average latency improvement
- throughput gain (req/s)
- pass/fail against:
  - 50% response-time reduction
  - 3x concurrent request handling
