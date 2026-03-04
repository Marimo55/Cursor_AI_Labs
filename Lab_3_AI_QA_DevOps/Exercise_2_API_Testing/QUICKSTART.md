# Quick Start Guide - REST API Test Suite

## Setup (5 minutes)

```bash
cd Exercise_2_API_Testing

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -e .
```

## Run Tests

### Run All Tests
```bash
pytest -v
```

Expected output:
```
======================== 106 passed in 61.25s ========================
```

### Run Specific Test Categories

```bash
# Authentication (15 tests)
pytest tests/test_auth.py -v

# Users (20 tests)
pytest tests/test_users.py -v

# Products (29 tests)
pytest tests/test_products.py -v

# Orders (27 tests)
pytest tests/test_orders.py -v

# Rate Limiting (5 tests)
pytest tests/test_rate_limiting.py -v

# Performance (14 tests)
pytest tests/test_performance.py -v
```

### Run Tests by Pattern

```bash
# Run all authentication tests
pytest -k "auth" -v

# Run all GET tests
pytest -k "get" -v

# Run all admin tests
pytest -k "admin" -v

# Run all validation tests
pytest -k "invalid or missing" -v
```

## Test the API Manually

### Start the Server
```bash
python api/server.py
```

Server runs on `http://localhost:5000`

### Example API Calls

#### 1. Register a User
```bash
curl -X POST http://localhost:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123",
    "name": "Test User"
  }'
```

#### 2. Login
```bash
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'
```

Save the token from the response!

#### 3. Create Product (Admin Only)
```bash
# First register an admin user
curl -X POST http://localhost:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "admin12345",
    "name": "Admin User",
    "role": "admin"
  }'

# Login as admin
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "admin12345"
  }'

# Create product with admin token
curl -X POST http://localhost:5000/products \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN_HERE" \
  -d '{
    "name": "Laptop",
    "price": 999.99,
    "category": "electronics",
    "stock": 10
  }'
```

#### 4. Get Products (No Auth Required)
```bash
curl http://localhost:5000/products
```

#### 5. Create Order
```bash
curl -X POST http://localhost:5000/orders \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_USER_TOKEN_HERE" \
  -d '{
    "items": [
      {"product_id": 1, "quantity": 2}
    ]
  }'
```

## API Endpoints Reference

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login and get JWT token

### Users (Auth Required)
- `GET /users` - List all users (admin only)
- `GET /users/:id` - Get user by ID
- `PUT /users/:id` - Update user
- `DELETE /users/:id` - Delete user (admin only)

### Products
- `GET /products` - List products (public)
- `GET /products?category=electronics` - Filter by category
- `GET /products?min_price=100&max_price=500` - Filter by price
- `GET /products/:id` - Get product by ID
- `POST /products` - Create product (admin only)
- `PUT /products/:id` - Update product (admin only)
- `DELETE /products/:id` - Delete product (admin only)

### Orders (Auth Required)
- `GET /orders` - List orders (user sees own, admin sees all)
- `GET /orders/:id` - Get order by ID
- `POST /orders` - Create order
- `PUT /orders/:id` - Update order status
- `DELETE /orders/:id` - Delete order (admin only)

### Health
- `GET /health` - Health check

## Test Coverage

| Category | Tests | What's Tested |
|----------|-------|---------------|
| **Authentication** | 15 | Registration, login, tokens, validation |
| **User Management** | 20 | CRUD operations, permissions, validation |
| **Product Catalog** | 29 | CRUD operations, filtering, validation |
| **Order Management** | 27 | CRUD operations, stock management, validation |
| **Rate Limiting** | 5 | 100 req/60s limit enforcement |
| **Performance** | 14 | < 500ms response time validation |
| **TOTAL** | **106** | **Complete API coverage** |

## What's Tested

✅ **All HTTP Methods**: GET, POST, PUT, DELETE  
✅ **Authentication**: JWT tokens, validation, expiration  
✅ **Authorization**: Admin vs user roles, permissions  
✅ **Input Validation**: Email, password, required fields, data types  
✅ **Error Responses**: 400, 401, 403, 404, 409, 429  
✅ **Rate Limiting**: 100 requests per 60 seconds  
✅ **Performance**: All endpoints respond under 500ms  
✅ **Business Logic**: Stock management, order totals, filtering  

## Troubleshooting

### Tests Failing?
```bash
# Make sure you're in the right directory
cd Exercise_2_API_Testing

# Activate virtual environment
source .venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
pip install -e .

# Run tests
pytest -v
```

### Server Won't Start?
```bash
# Check if port 5000 is already in use
lsof -i :5000

# Kill the process if needed
kill -9 <PID>

# Start server again
python api/server.py
```

### Rate Limit Test Slow?
The rate limit window reset test sleeps for 61 seconds to verify the time window resets properly. This is expected behavior.

## Next Steps

1. ✅ Run all tests: `pytest -v`
2. ✅ Check test results: See `TEST_RESULTS.md`
3. ✅ Review coverage: See `docs/test_coverage.md`
4. ✅ Read API docs: See `README.md`
5. ✅ Try manual testing: Start server and use curl commands above

## Success Criteria

All tests should pass:
```
======================== 106 passed in ~61s ========================
```

If you see this, congratulations! The API test suite is working perfectly.
