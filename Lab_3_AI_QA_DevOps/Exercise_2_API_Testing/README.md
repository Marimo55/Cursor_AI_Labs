# REST API Test Suite

Comprehensive test suite for a REST API with user management, product catalog, and order management endpoints.

## Features Tested

### API Endpoints
- **Authentication**: Register, Login, Token validation
- **User Management**: GET, POST, PUT, DELETE operations
- **Product Catalog**: CRUD operations with filtering
- **Order Management**: Create, retrieve, update, delete orders

### Test Coverage
- ✅ **Authentication & Authorization**: JWT tokens, role-based access control
- ✅ **Input Validation**: Email format, password strength, data types
- ✅ **Error Responses**: 400, 401, 403, 404, 409, 429 status codes
- ✅ **Rate Limiting**: 100 requests per 60 seconds per IP
- ✅ **Performance**: All endpoints respond under 500ms
- ✅ **CRUD Operations**: Complete coverage for all resources
- ✅ **Authorization**: Admin vs regular user permissions
- ✅ **Business Logic**: Stock management, order totals, data integrity

## Project Structure

```
Exercise_2_API_Testing/
├── api/
│   ├── __init__.py
│   └── server.py          # Flask REST API server
├── tests/
│   ├── __init__.py
│   ├── conftest.py        # Pytest fixtures and configuration
│   ├── test_auth.py       # Authentication tests (17 tests)
│   ├── test_users.py      # User management tests (20 tests)
│   ├── test_products.py   # Product catalog tests (32 tests)
│   ├── test_orders.py     # Order management tests (30 tests)
│   ├── test_rate_limiting.py  # Rate limit tests (5 tests)
│   └── test_performance.py    # Performance tests (15 tests)
├── docs/
│   ├── api_documentation.md
│   └── test_coverage.md
├── requirements.txt
├── setup.py
└── README.md
```

## Setup

```bash
cd Exercise_2_API_Testing

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -e .
```

## Running Tests

### Run All Tests
```bash
pytest -v
```

### Run Specific Test Categories
```bash
# Authentication tests
pytest tests/test_auth.py -v

# User management tests
pytest tests/test_users.py -v

# Product catalog tests
pytest tests/test_products.py -v

# Order management tests
pytest tests/test_orders.py -v

# Rate limiting tests
pytest tests/test_rate_limiting.py -v

# Performance tests
pytest tests/test_performance.py -v
```

### Run with Coverage
```bash
pytest --cov=api --cov-report=html
```

### Run Performance Tests Only
```bash
pytest tests/test_performance.py -v
```

## Test Statistics

- **Total Tests**: 119
- **Authentication**: 17 tests
- **User Management**: 20 tests
- **Product Catalog**: 32 tests
- **Order Management**: 30 tests
- **Rate Limiting**: 5 tests
- **Performance**: 15 tests

## API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login and get JWT token

### Users
- `GET /users` - List all users (admin only)
- `GET /users/:id` - Get user by ID
- `PUT /users/:id` - Update user
- `DELETE /users/:id` - Delete user (admin only)

### Products
- `GET /products` - List products (with filtering)
- `GET /products/:id` - Get product by ID
- `POST /products` - Create product (admin only)
- `PUT /products/:id` - Update product (admin only)
- `DELETE /products/:id` - Delete product (admin only)

### Orders
- `GET /orders` - List orders (user sees own, admin sees all)
- `GET /orders/:id` - Get order by ID
- `POST /orders` - Create order
- `PUT /orders/:id` - Update order status
- `DELETE /orders/:id` - Delete order (admin only)

### Health
- `GET /health` - Health check endpoint

## Test Categories

### 1. Authentication Tests
- User registration with validation
- Login with credentials
- Token generation and validation
- Expired token handling
- Invalid token handling
- Missing authorization

### 2. Authorization Tests
- Role-based access control (admin vs user)
- Resource ownership validation
- Permission checks for all endpoints

### 3. Input Validation Tests
- Required field validation
- Email format validation
- Password strength validation
- Numeric field validation
- Data type validation
- Boundary value testing

### 4. Error Response Tests
- 400 Bad Request (invalid input)
- 401 Unauthorized (missing/invalid auth)
- 403 Forbidden (insufficient permissions)
- 404 Not Found (resource doesn't exist)
- 409 Conflict (duplicate email)
- 429 Too Many Requests (rate limit)

### 5. Rate Limiting Tests
- Normal usage within limits
- Exceeding rate limits
- Rate limit per IP address
- Rate limit window reset

### 6. Performance Tests
- Response time under 500ms for all endpoints
- Concurrent request handling
- Query performance with filters
- Average response time validation

### 7. Business Logic Tests
- Stock reduction on order creation
- Order total calculation
- Product filtering
- User-order relationship
- Data integrity

## Running the API Server

For manual testing or development:

```bash
python api/server.py
```

The server will start on `http://localhost:5000`

## Example Usage

### Register a User
```bash
curl -X POST http://localhost:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123",
    "name": "Test User"
  }'
```

### Login
```bash
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'
```

### Get Products (No Auth Required)
```bash
curl http://localhost:5000/products
```

### Create Product (Admin Only)
```bash
curl -X POST http://localhost:5000/products \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -d '{
    "name": "New Product",
    "price": 99.99,
    "stock": 10
  }'
```

## Requirements Met

✅ **GET, POST, PUT, DELETE operations** - All HTTP methods tested  
✅ **Authentication** - JWT token-based auth with login/register  
✅ **Authorization** - Role-based access control (admin/user)  
✅ **Input validation** - Email, password, numeric fields, required fields  
✅ **Error responses** - All error codes (400, 401, 403, 404, 409, 429)  
✅ **Rate limiting** - 100 requests per 60 seconds  
✅ **Performance** - All endpoints respond under 500ms  
✅ **User management** - Complete CRUD operations  
✅ **Product catalog** - CRUD with filtering capabilities  
✅ **Orders** - Create, retrieve, update with business logic  

## Notes

- The API uses in-memory storage for testing purposes
- JWT tokens expire after 24 hours
- Rate limiting is per IP address
- Admin users can access all resources
- Regular users can only access their own data
- All passwords must be at least 8 characters
- Email validation uses regex pattern matching
