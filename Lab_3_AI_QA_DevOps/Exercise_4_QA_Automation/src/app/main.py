"""
Main application module
Simple Flask application for QA testing
"""
from flask import Flask, jsonify, request, render_template_string
from functools import wraps
import jwt
import datetime
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-prod')

USERS = {
    'testuser': {
        'password': 'testpass123',
        'email': 'testuser@example.com',
        'id': 1
    }
}


def token_required(f):
    """Decorator to require valid JWT token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        
        try:
            if token.startswith('Bearer '):
                token = token[7:]
            jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401
        
        return f(*args, **kwargs)
    
    return decorated


@app.route('/')
def home():
    """Home page"""
    return render_template_string('''
        <!DOCTYPE html>
        <html>
        <head>
            <title>QA Test Application</title>
        </head>
        <body>
            <h1>Welcome to QA Test Application</h1>
            <a href="/login">Login</a>
        </body>
        </html>
    ''')


@app.route('/login')
def login_page():
    """Login page"""
    return render_template_string('''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Login - QA Test Application</title>
        </head>
        <body>
            <h1>Login</h1>
            <form id="login-form">
                <input type="text" id="username" placeholder="Username" />
                <input type="password" id="password" placeholder="Password" />
                <input type="checkbox" id="remember-me" />
                <label>Remember Me</label>
                <button type="submit" id="login-button">Login</button>
            </form>
            <a href="/signup">Sign Up</a>
            <a href="/forgot-password">Forgot Password?</a>
            <div class="error-message" style="display:none;"></div>
        </body>
        </html>
    ''')


@app.route('/dashboard')
def dashboard():
    """Dashboard page"""
    return render_template_string('''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Dashboard - QA Test Application</title>
        </head>
        <body>
            <div class="welcome-message">Welcome, User!</div>
            <div id="user-profile">Profile</div>
            <button id="logout-button">Logout</button>
            
            <div class="menu-item">Home</div>
            <div class="menu-item">Profile</div>
            <div class="menu-item">Settings</div>
            
            <input type="text" id="search" placeholder="Search..." />
            <button id="search-button">Search</button>
            
            <div class="notification-badge">3</div>
            <div class="notification">New message</div>
            
            <a id="settings-link" href="/settings">Settings</a>
            <a id="help-link" href="/help">Help</a>
            
            <div id="stats-widget" class="widget-container">
                <div class="stat-item">
                    <span class="stat-label">Users</span>
                    <span class="stat-value">100</span>
                </div>
            </div>
            
            <div id="chart-widget" class="widget-container">Chart</div>
            <div id="activity-widget" class="widget-container">Activity</div>
        </body>
        </html>
    ''')


@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.datetime.utcnow().isoformat()
    }), 200


@app.route('/api/auth/login', methods=['POST'])
def api_login():
    """API login endpoint"""
    data = request.get_json()
    
    if not data or 'username' not in data or 'password' not in data:
        return jsonify({'error': 'Missing credentials'}), 400
    
    username = data['username']
    password = data['password']
    
    user = USERS.get(username)
    
    if not user or user['password'] != password:
        return jsonify({'error': 'Invalid credentials'}), 401
    
    token = jwt.encode({
        'user_id': user['id'],
        'username': username,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }, app.config['SECRET_KEY'], algorithm='HS256')
    
    return jsonify({
        'token': token,
        'user': {
            'id': user['id'],
            'username': username,
            'email': user['email']
        }
    }), 200


@app.route('/api/user/profile', methods=['GET'])
@token_required
def get_profile():
    """Get user profile"""
    return jsonify({
        'username': 'testuser',
        'email': 'testuser@example.com',
        'id': 1
    }), 200


@app.route('/api/user/profile', methods=['PUT'])
@token_required
def update_profile():
    """Update user profile"""
    data = request.get_json()
    return jsonify({
        'message': 'Profile updated successfully',
        'data': data
    }), 200


@app.route('/api/users', methods=['GET'])
@token_required
def get_users():
    """Get users list"""
    return jsonify([
        {'id': 1, 'username': 'testuser', 'email': 'testuser@example.com'},
        {'id': 2, 'username': 'user2', 'email': 'user2@example.com'}
    ]), 200


@app.route('/api/users', methods=['POST'])
def create_user():
    """Create new user"""
    data = request.get_json()
    
    if not data or 'username' not in data or 'password' not in data:
        return jsonify({'error': 'Missing required fields'}), 400
    
    return jsonify({
        'id': 3,
        'username': data['username'],
        'email': data.get('email', '')
    }), 201


@app.route('/api/users/<int:user_id>', methods=['DELETE'])
@token_required
def delete_user(user_id):
    """Delete user"""
    return jsonify({'message': f'User {user_id} deleted'}), 200


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    port = int(os.getenv('APP_PORT', 8000))
    debug = os.getenv('APP_ENV', 'production') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)
