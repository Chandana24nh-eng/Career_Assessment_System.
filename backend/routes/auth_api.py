from flask import Blueprint, jsonify, request
from datetime import datetime
import random
import string
from models.user_model import User

bp = Blueprint('auth', __name__, url_prefix='/api')

# Initialize MongoDB user model
user_model = User()

def generate_user_id():
    """Generate a random user ID"""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=16))

@bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    phone = data.get('phone', '')  # Default to empty string if not provided
    password = data.get('password')

    if not name or not email or not password:
        return jsonify({'error': 'Name, email, and password are required'}), 400

    # Validate email format
    if '@' not in email or '.' not in email:
        return jsonify({'error': 'Please provide a valid email address'}), 400

    # Create user using MongoDB
    result, status_code = user_model.create_user(name, email, password, phone)
    return jsonify(result), status_code

@bp.route('/login', methods=['POST'])
def login():
    """Login a user"""
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'error': 'Email and password are required'}), 400

    # Authenticate user using MongoDB
    result, status_code = user_model.authenticate_user(email, password)
    return jsonify(result), status_code
