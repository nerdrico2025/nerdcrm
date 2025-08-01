from functools import wraps
from flask import request, jsonify, session, redirect, url_for, flash
from flask_jwt_extended import jwt_required, get_jwt_identity, verify_jwt_in_request
from models import User
import logging

def login_required(f):
    """Decorator that requires user to be logged in via session"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Por favor, faça login para acessar esta página.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def api_key_required(f):
    """Decorator that requires valid API key for webhook endpoints"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key') or request.args.get('api_key')
        # Simple API key validation - in production, store this securely
        valid_api_key = "crm_webhook_key_2024"  # This should be in environment variables
        
        if not api_key or api_key != valid_api_key:
            return jsonify({'error': 'Invalid or missing API key'}), 401
        
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    """Get current user from session"""
    if 'user_id' in session:
        return User.query.get(session['user_id'])
    return None

def login_user(user):
    """Log in user by setting session"""
    session['user_id'] = user.id
    session['user_name'] = user.name
    session['user_email'] = user.email
    logging.info(f"User {user.email} logged in")

def logout_user():
    """Log out user by clearing session"""
    user_email = session.get('user_email', 'Unknown')
    session.clear()
    logging.info(f"User {user_email} logged out")
