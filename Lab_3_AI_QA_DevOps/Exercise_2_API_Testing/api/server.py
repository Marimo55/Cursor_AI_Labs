from flask import Flask, request, jsonify
from functools import wraps
from datetime import datetime, timedelta
import jwt
import time
from collections import defaultdict
import re

app = Flask(__name__)
app.config['SECRET_KEY'] = 'test-secret-key-do-not-use-in-production'

# In-memory data stores
users_db = {}
products_db = {}
orders_db = {}
user_id_counter = 1
product_id_counter = 1
order_id_counter = 1

# Rate limiting
rate_limit_store = defaultdict(list)
RATE_LIMIT_WINDOW = 60
RATE_LIMIT_MAX_REQUESTS = 100


def rate_limit_check(identifier):
    now = time.time()
    requests = rate_limit_store[identifier]
    requests = [req_time for req_time in requests if now - req_time < RATE_LIMIT_WINDOW]
    rate_limit_store[identifier] = requests
    
    if len(requests) >= RATE_LIMIT_MAX_REQUESTS:
        return False
    
    requests.append(now)
    return True


def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'error': 'Missing authorization token'}), 401
        
        if not token.startswith('Bearer '):
            return jsonify({'error': 'Invalid authorization format'}), 401
        
        token = token.split('Bearer ')[1]
        
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            request.user_id = payload['user_id']
            request.user_role = payload.get('role', 'user')
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401
        
        return f(*args, **kwargs)
    
    return decorated


def require_role(role):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if request.user_role != role:
                return jsonify({'error': 'Insufficient permissions'}), 403
            return f(*args, **kwargs)
        return decorated
    return decorator


def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


@app.before_request
def check_rate_limit():
    identifier = request.remote_addr
    if not rate_limit_check(identifier):
        return jsonify({'error': 'Rate limit exceeded'}), 429


@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'timestamp': datetime.utcnow().isoformat()}), 200


@app.route('/auth/register', methods=['POST'])
def register():
    global user_id_counter
    data = request.get_json(silent=True)
    
    if not data:
        return jsonify({'error': 'Request body required'}), 400
    
    email = data.get('email')
    password = data.get('password')
    name = data.get('name')
    
    if not email or not password or not name:
        return jsonify({'error': 'Missing required fields: email, password, name'}), 400
    
    if not validate_email(email):
        return jsonify({'error': 'Invalid email format'}), 400
    
    if len(password) < 8:
        return jsonify({'error': 'Password must be at least 8 characters'}), 400
    
    if email in [u['email'] for u in users_db.values()]:
        return jsonify({'error': 'Email already registered'}), 409
    
    user = {
        'id': user_id_counter,
        'email': email,
        'password': password,
        'name': name,
        'role': data.get('role', 'user'),
        'created_at': datetime.utcnow().isoformat()
    }
    
    users_db[user_id_counter] = user
    user_id_counter += 1
    
    user_response = {k: v for k, v in user.items() if k != 'password'}
    return jsonify(user_response), 201


@app.route('/auth/login', methods=['POST'])
def login():
    data = request.get_json(silent=True)
    
    if not data:
        return jsonify({'error': 'Request body required'}), 400
    
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({'error': 'Missing email or password'}), 400
    
    user = next((u for u in users_db.values() if u['email'] == email), None)
    
    if not user or user['password'] != password:
        return jsonify({'error': 'Invalid credentials'}), 401
    
    token = jwt.encode({
        'user_id': user['id'],
        'role': user['role'],
        'exp': datetime.utcnow() + timedelta(hours=24)
    }, app.config['SECRET_KEY'], algorithm='HS256')
    
    return jsonify({
        'token': token,
        'user': {k: v for k, v in user.items() if k != 'password'}
    }), 200


@app.route('/users', methods=['GET'])
@require_auth
@require_role('admin')
def get_users():
    users = [{k: v for k, v in u.items() if k != 'password'} for u in users_db.values()]
    return jsonify({'users': users, 'total': len(users)}), 200


@app.route('/users/<int:user_id>', methods=['GET'])
@require_auth
def get_user(user_id):
    if request.user_role != 'admin' and request.user_id != user_id:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    user = users_db.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    user_response = {k: v for k, v in user.items() if k != 'password'}
    return jsonify(user_response), 200


@app.route('/users/<int:user_id>', methods=['PUT'])
@require_auth
def update_user(user_id):
    if request.user_role != 'admin' and request.user_id != user_id:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    user = users_db.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'Request body required'}), 400
    
    if 'email' in data:
        if not validate_email(data['email']):
            return jsonify({'error': 'Invalid email format'}), 400
        if data['email'] != user['email'] and data['email'] in [u['email'] for u in users_db.values()]:
            return jsonify({'error': 'Email already in use'}), 409
        user['email'] = data['email']
    
    if 'name' in data:
        user['name'] = data['name']
    
    if 'password' in data:
        if len(data['password']) < 8:
            return jsonify({'error': 'Password must be at least 8 characters'}), 400
        user['password'] = data['password']
    
    user['updated_at'] = datetime.utcnow().isoformat()
    
    user_response = {k: v for k, v in user.items() if k != 'password'}
    return jsonify(user_response), 200


@app.route('/users/<int:user_id>', methods=['DELETE'])
@require_auth
@require_role('admin')
def delete_user(user_id):
    if user_id not in users_db:
        return jsonify({'error': 'User not found'}), 404
    
    del users_db[user_id]
    return '', 204


@app.route('/products', methods=['GET'])
def get_products():
    category = request.args.get('category')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    
    products = list(products_db.values())
    
    if category:
        products = [p for p in products if p.get('category') == category]
    
    if min_price is not None:
        products = [p for p in products if p['price'] >= min_price]
    
    if max_price is not None:
        products = [p for p in products if p['price'] <= max_price]
    
    return jsonify({'products': products, 'total': len(products)}), 200


@app.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    product = products_db.get(product_id)
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    return jsonify(product), 200


@app.route('/products', methods=['POST'])
@require_auth
@require_role('admin')
def create_product():
    global product_id_counter
    data = request.get_json(silent=True)
    
    if not data:
        return jsonify({'error': 'Request body required'}), 400
    
    name = data.get('name')
    price = data.get('price')
    
    if not name or price is None:
        return jsonify({'error': 'Missing required fields: name, price'}), 400
    
    if not isinstance(price, (int, float)) or price < 0:
        return jsonify({'error': 'Price must be a non-negative number'}), 400
    
    stock = data.get('stock', 0)
    if not isinstance(stock, int) or stock < 0:
        return jsonify({'error': 'Stock must be a non-negative integer'}), 400
    
    product = {
        'id': product_id_counter,
        'name': name,
        'description': data.get('description', ''),
        'price': price,
        'category': data.get('category', 'general'),
        'stock': stock,
        'created_at': datetime.utcnow().isoformat()
    }
    
    products_db[product_id_counter] = product
    product_id_counter += 1
    
    return jsonify(product), 201


@app.route('/products/<int:product_id>', methods=['PUT'])
@require_auth
@require_role('admin')
def update_product(product_id):
    product = products_db.get(product_id)
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'Request body required'}), 400
    
    if 'name' in data:
        product['name'] = data['name']
    
    if 'price' in data:
        if not isinstance(data['price'], (int, float)) or data['price'] < 0:
            return jsonify({'error': 'Price must be a non-negative number'}), 400
        product['price'] = data['price']
    
    if 'stock' in data:
        if not isinstance(data['stock'], int) or data['stock'] < 0:
            return jsonify({'error': 'Stock must be a non-negative integer'}), 400
        product['stock'] = data['stock']
    
    if 'description' in data:
        product['description'] = data['description']
    
    if 'category' in data:
        product['category'] = data['category']
    
    product['updated_at'] = datetime.utcnow().isoformat()
    
    return jsonify(product), 200


@app.route('/products/<int:product_id>', methods=['DELETE'])
@require_auth
@require_role('admin')
def delete_product(product_id):
    if product_id not in products_db:
        return jsonify({'error': 'Product not found'}), 404
    
    del products_db[product_id]
    return '', 204


@app.route('/orders', methods=['GET'])
@require_auth
def get_orders():
    if request.user_role == 'admin':
        orders = list(orders_db.values())
    else:
        orders = [o for o in orders_db.values() if o['user_id'] == request.user_id]
    
    return jsonify({'orders': orders, 'total': len(orders)}), 200


@app.route('/orders/<int:order_id>', methods=['GET'])
@require_auth
def get_order(order_id):
    order = orders_db.get(order_id)
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    
    if request.user_role != 'admin' and order['user_id'] != request.user_id:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    return jsonify(order), 200


@app.route('/orders', methods=['POST'])
@require_auth
def create_order():
    global order_id_counter
    data = request.get_json(silent=True)
    
    if not data:
        return jsonify({'error': 'Request body required'}), 400
    
    items = data.get('items')
    
    if not items or not isinstance(items, list) or len(items) == 0:
        return jsonify({'error': 'Order must contain at least one item'}), 400
    
    total = 0
    order_items = []
    
    for item in items:
        product_id = item.get('product_id')
        quantity = item.get('quantity', 1)
        
        if not product_id:
            return jsonify({'error': 'Each item must have a product_id'}), 400
        
        if not isinstance(quantity, int) or quantity <= 0:
            return jsonify({'error': 'Quantity must be a positive integer'}), 400
        
        product = products_db.get(product_id)
        if not product:
            return jsonify({'error': f'Product {product_id} not found'}), 404
        
        if product['stock'] < quantity:
            return jsonify({'error': f'Insufficient stock for product {product_id}'}), 400
        
        product['stock'] -= quantity
        
        item_total = product['price'] * quantity
        total += item_total
        
        order_items.append({
            'product_id': product_id,
            'product_name': product['name'],
            'quantity': quantity,
            'unit_price': product['price'],
            'subtotal': item_total
        })
    
    order = {
        'id': order_id_counter,
        'user_id': request.user_id,
        'items': order_items,
        'total': total,
        'status': 'pending',
        'created_at': datetime.utcnow().isoformat()
    }
    
    orders_db[order_id_counter] = order
    order_id_counter += 1
    
    return jsonify(order), 201


@app.route('/orders/<int:order_id>', methods=['PUT'])
@require_auth
def update_order(order_id):
    order = orders_db.get(order_id)
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    
    if request.user_role != 'admin' and order['user_id'] != request.user_id:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'Request body required'}), 400
    
    if 'status' in data:
        valid_statuses = ['pending', 'processing', 'shipped', 'delivered', 'cancelled']
        if data['status'] not in valid_statuses:
            return jsonify({'error': f'Invalid status. Must be one of: {", ".join(valid_statuses)}'}), 400
        order['status'] = data['status']
    
    order['updated_at'] = datetime.utcnow().isoformat()
    
    return jsonify(order), 200


@app.route('/orders/<int:order_id>', methods=['DELETE'])
@require_auth
def delete_order(order_id):
    order = orders_db.get(order_id)
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    
    if request.user_role != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    del orders_db[order_id]
    return '', 204


def reset_database():
    global users_db, products_db, orders_db
    global user_id_counter, product_id_counter, order_id_counter
    global rate_limit_store
    
    users_db = {}
    products_db = {}
    orders_db = {}
    user_id_counter = 1
    product_id_counter = 1
    order_id_counter = 1
    rate_limit_store = defaultdict(list)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
