from functools import wraps
from flask import jsonify, current_app
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity, get_jwt
from models import User, RevokedToken, UserRole

def token_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            jti = get_jwt()['jti']
            
            # Check if token is revoked
            revoked_token = RevokedToken.query.filter_by(jti=jti).first()
            if revoked_token:
                return jsonify({'message': 'Token has been revoked'}), 401
                
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({'message': 'Token is invalid or missing'}), 401
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            current_user_id = get_jwt_identity()
            user = User.query.get(current_user_id)
            
            if not user or not user.is_active or not user.is_admin():
                return jsonify({'message': 'Admin access required'}), 403
                
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({'message': 'Authorization failed'}), 401
    return decorated_function

def role_required(*allowed_roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                verify_jwt_in_request()
                current_user_id = get_jwt_identity()
                user = User.query.get(current_user_id)
                
                if not user or not user.is_active:
                    return jsonify({'message': 'User not found or inactive'}), 403
                
                if user.role not in allowed_roles:
                    return jsonify({'message': f'Access denied. Required roles: {[role.value for role in allowed_roles]}'}), 403
                    
                return f(*args, **kwargs)
            except Exception as e:
                return jsonify({'message': 'Authorization failed'}), 401
        return decorated_function
    return decorator

def get_current_user():
    try:
        verify_jwt_in_request()
        current_user_id = get_jwt_identity()
        return User.query.get(current_user_id)
    except:
        return None
