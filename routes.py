from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt
from datetime import datetime
from models import db, User, RevokedToken, UserRole, Product, Sale, InventoryMovement, ShortageItem, Category, Location
from auth import token_required, admin_required, role_required, get_current_user

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')
user_bp = Blueprint('users', __name__, url_prefix='/api/users')
admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')
public_bp = Blueprint('public', __name__, url_prefix='/api/public')

# Pet Shop API Blueprints
products_bp = Blueprint('products', __name__, url_prefix='/api/products')
sales_bp = Blueprint('sales', __name__, url_prefix='/api/sales')
movements_bp = Blueprint('movements', __name__, url_prefix='/api/movements')
shortages_bp = Blueprint('shortages', __name__, url_prefix='/api/shortages')

@public_bp.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'message': 'Flask API is running'}), 200

@public_bp.route('/info', methods=['GET'])
def public_info():
    return jsonify({
        'app': 'Flask Backend API',
        'version': '1.0.0',
        'endpoints': {
            'auth': '/api/auth',
            'users': '/api/users',
            'admin': '/api/admin',
            'public': '/api/public'
        }
    }), 200

@auth_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        if not data or not data.get('username') or not data.get('email') or not data.get('password'):
            return jsonify({'message': 'Missing required fields'}), 400
        
        # Check if user already exists
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'message': 'Username already exists'}), 400
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'message': 'Email already exists'}), 400
        
        # Create new user
        user = User(
            username=data['username'],
            email=data['email'],
            role=UserRole.USER  # Default role
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'message': 'User created successfully',
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Registration failed', 'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        if not data or not data.get('username') or not data.get('password'):
            return jsonify({'message': 'Missing username or password'}), 400
        
        user = User.query.filter_by(username=data['username']).first()
        
        if not user or not user.check_password(data['password']) or not user.is_active:
            return jsonify({'message': 'Invalid credentials'}), 401
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Create access token
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'access_token': access_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'message': 'Login failed', 'error': str(e)}), 500

@auth_bp.route('/logout', methods=['POST'])
@token_required
def logout():
    try:
        jti = get_jwt()['jti']
        revoked_token = RevokedToken(jti=jti)
        db.session.add(revoked_token)
        db.session.commit()
        
        return jsonify({'message': 'Successfully logged out'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Logout failed', 'error': str(e)}), 500

@user_bp.route('/profile', methods=['GET'])
@token_required
def get_profile():
    try:
        current_user = get_current_user()
        if not current_user:
            return jsonify({'message': 'User not found'}), 404
        
        return jsonify({'user': current_user.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'message': 'Failed to get profile', 'error': str(e)}), 500

@user_bp.route('/profile', methods=['PUT'])
@token_required
def update_profile():
    try:
        current_user = get_current_user()
        if not current_user:
            return jsonify({'message': 'User not found'}), 404
        
        data = request.get_json()
        
        if 'email' in data:
            # Check if email is already taken by another user
            existing_user = User.query.filter_by(email=data['email']).first()
            if existing_user and existing_user.id != current_user.id:
                return jsonify({'message': 'Email already exists'}), 400
            current_user.email = data['email']
        
        if 'password' in data:
            current_user.set_password(data['password'])
        
        db.session.commit()
        
        return jsonify({
            'message': 'Profile updated successfully',
            'user': current_user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to update profile', 'error': str(e)}), 500

@admin_bp.route('/users', methods=['GET'])
@admin_required
def get_all_users():
    try:
        users = User.query.all()
        return jsonify({
            'users': [user.to_dict() for user in users]
        }), 200
        
    except Exception as e:
        return jsonify({'message': 'Failed to get users', 'error': str(e)}), 500

@admin_bp.route('/users/<int:user_id>', methods=['PUT'])
@admin_required
def update_user(user_id):
    try:
        user = User.query.get_or_404(user_id)
        data = request.get_json()
        
        if 'role' in data:
            try:
                user.role = UserRole(data['role'])
            except ValueError:
                return jsonify({'message': 'Invalid role'}), 400
        
        if 'is_active' in data:
            user.is_active = data['is_active']
        
        db.session.commit()
        
        return jsonify({
            'message': 'User updated successfully',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to update user', 'error': str(e)}), 500

@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    try:
        user = User.query.get_or_404(user_id)
        
        if user.id == get_jwt_identity():
            return jsonify({'message': 'Cannot delete your own account'}), 400
        
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({'message': 'User deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to delete user', 'error': str(e)}), 500

@user_bp.route('/moderator-data', methods=['GET'])
@role_required(UserRole.MODERATOR, UserRole.ADMIN)
def get_moderator_data():
    try:
        # Example of moderator-only data
        active_users = User.query.filter_by(is_active=True).count()
        total_users = User.query.count()
        
        return jsonify({
            'stats': {
                'total_users': total_users,
                'active_users': active_users,
                'inactive_users': total_users - active_users
            }
        }), 200
        
    except Exception as e:
        return jsonify({'message': 'Failed to get moderator data', 'error': str(e)}), 500

# ============ PRODUCTS ENDPOINTS ============
@products_bp.route('/products', methods=['GET'])
def get_products():
    try:
        products = Product.query.all()  
        return jsonify([product.to_dict() for product in products]), 200
    except Exception as e:
        return jsonify({'message': 'Failed to get products', 'error': str(e)}), 500

@products_bp.route('/products/<string:product_id>', methods=['GET'])
def get_product(product_id):
    try:
        product = Product.query.get_or_404(product_id)
        return jsonify(product.to_dict()), 200
    except Exception as e:
        return jsonify({'message': 'Failed to get product', 'error': str(e)}), 500

@products_bp.route('/products', methods=['POST'])
def create_product():
    try:
        data = request.get_json()
        if not data or not data.get('name') or not data.get('category') or not data.get('purchasePrice') or not data.get('salePrice'):
            return jsonify({'message': 'Missing required fields: name, category, purchasePrice, salePrice'}), 400

        new_product = Product(
            id=data.get('id'),
            name=data['name'],
            description=data.get('description', ''),
            category=Category(data['category']),
            supplier=data.get('supplier'),
            purchase_price=data['purchasePrice'],
            sale_price=data['salePrice'],
            stock_deposito=data.get('stockDeposito', 0),
            stock_local=data.get('stockLocal', 0),
            weight=data.get('weight'),
            picture=data.get('picture')
        )
        db.session.add(new_product)
        db.session.commit()
        return jsonify(new_product.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to create product', 'error': str(e)}), 500

@products_bp.route('/products/<string:product_id>', methods=['PUT'])
def update_product(product_id):
    try:
        product = Product.query.get_or_404(product_id)
        data = request.get_json()

        if 'name' in data:
            product.name = data['name']
        if 'description' in data:
            product.description = data['description']
        if 'category' in data:
            product.category = Category(data['category'])
        if 'supplier' in data:
            product.supplier = data['supplier']
        if 'purchasePrice' in data:
            product.purchase_price = data['purchasePrice']
        if 'salePrice' in data:
            product.sale_price = data['salePrice']
        if 'stockDeposito' in data:
            product.stock_deposito = data['stockDeposito']
        if 'stockLocal' in data:
            product.stock_local = data['stockLocal']
        if 'weight' in data:
            product.weight = data['weight']
        if 'picture' in data:
            product.picture = data['picture']

        db.session.commit()
        return jsonify(product.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to update product', 'error': str(e)}), 500

@products_bp.route('/products/<string:product_id>', methods=['DELETE'])
def delete_product(product_id):
    try:
        product = Product.query.get_or_404(product_id)
        db.session.delete(product)
        db.session.commit()
        return '', 204
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to delete product', 'error': str(e)}), 500

# ============ SALES ENDPOINTS ============
@sales_bp.route('/sales', methods=['GET'])
def get_sales():
    try:
        sales = Sale.query.order_by(Sale.date.desc()).all()
        return jsonify([sale.to_dict() for sale in sales]), 200
    except Exception as e:
        return jsonify({'message': 'Failed to get sales', 'error': str(e)}), 500

@sales_bp.route('/sales', methods=['POST'])
def create_sale():
    try:
        data = request.get_json()
        if not data or not data.get('productId') or not data.get('quantity'):
            return jsonify({'message': 'Missing required fields: productId, quantity'}), 400

        product = Product.query.get(data['productId'])
        if not product:
            return jsonify({'message': 'Product not found'}), 404

        # Check stock (local first, then deposito)
        available = product.stock_local + product.stock_deposito
        if available < data['quantity']:
            return jsonify({'message': 'Insufficient stock', 'available': available}), 400

        # Deduct from stock
        if product.stock_local >= data['quantity']:
            product.stock_local -= data['quantity']
        else:
            remaining = data['quantity'] - product.stock_local
            product.stock_local = 0
            product.stock_deposito -= remaining

        # Create sale record
        new_sale = Sale(
            id=data.get('id'),
            product_id=data['productId'],
            product_name=product.name,
            quantity=data['quantity'],
            unit_price=product.sale_price,
            total=product.sale_price * data['quantity']
        )
        db.session.add(new_sale)
        db.session.commit()
        return jsonify(new_sale.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to create sale', 'error': str(e)}), 500

# ============ INVENTORY MOVEMENT ENDPOINTS ============
@movements_bp.route('/movements', methods=['GET'])
def get_movements():
    try:
        movements = InventoryMovement.query.order_by(InventoryMovement.date.desc()).all()
        return jsonify([movement.to_dict() for movement in movements]), 200
    except Exception as e:
        return jsonify({'message': 'Failed to get movements', 'error': str(e)}), 500

@movements_bp.route('/movements', methods=['POST'])
def create_movement():
    try:
        data = request.get_json()
        if not data or not data.get('productId') or not data.get('quantity') or not data.get('from') or not data.get('to'):
            return jsonify({'message': 'Missing required fields: productId, quantity, from, to'}), 400

        product = Product.query.get(data['productId'])
        if not product:
            return jsonify({'message': 'Product not found'}), 404

        from_loc = Location(data['from'])
        to_loc = Location(data['to'])

        # Check source stock
        source_stock = product.stock_deposito if from_loc == Location.DEPOSITO else product.stock_local
        if source_stock < data['quantity']:
            return jsonify({'message': 'Insufficient stock at source', 'available': source_stock}), 400

        # Update stock
        if from_loc == Location.DEPOSITO:
            product.stock_deposito -= data['quantity']
            product.stock_local += data['quantity']
        else:
            product.stock_local -= data['quantity']
            product.stock_deposito += data['quantity']

        # Create movement record
        new_movement = InventoryMovement(
            id=data.get('id'),
            product_id=data['productId'],
            product_name=product.name,
            quantity=data['quantity'],
            from_location=from_loc,
            to_location=to_loc
        )
        db.session.add(new_movement)
        db.session.commit()
        return jsonify(new_movement.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to create movement', 'error': str(e)}), 500

# ============ SHORTAGES ENDPOINTS ============
@shortages_bp.route('/shortages', methods=['GET'])
def get_shortages():
    try:
        shortages = ShortageItem.query.order_by(ShortageItem.added_at.desc()).all()
        return jsonify([shortage.to_dict() for shortage in shortages]), 200
    except Exception as e:
        return jsonify({'message': 'Failed to get shortages', 'error': str(e)}), 500

@shortages_bp.route('/shortages', methods=['POST'])
def create_shortage():
    try:
        data = request.get_json()
        if not data or not data.get('productId') or not data.get('quantityToOrder'):
            return jsonify({'message': 'Missing required fields: productId, quantityToOrder'}), 400

        product = Product.query.get(data['productId'])
        if not product:
            return jsonify({'message': 'Product not found'}), 404

        # Check if already exists
        existing = ShortageItem.query.filter_by(product_id=data['productId']).first()
        if existing:
            existing.quantity_to_order = data['quantityToOrder']
            existing.current_stock_local = product.stock_local
            existing.current_stock_deposito = product.stock_deposito
            db.session.commit()
            return jsonify(existing.to_dict()), 200

        new_shortage = ShortageItem(
            id=data.get('id'),
            product_id=data['productId'],
            product_name=product.name,
            category=product.category,
            supplier=product.supplier,
            quantity_to_order=data['quantityToOrder'],
            current_stock_local=product.stock_local,
            current_stock_deposito=product.stock_deposito,
            purchase_price=product.purchase_price
        )
        db.session.add(new_shortage)
        db.session.commit()
        return jsonify(new_shortage.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to create shortage', 'error': str(e)}), 500

@shortages_bp.route('/shortages/<string:shortage_id>', methods=['PUT'])
def update_shortage(shortage_id):
    try:
        shortage = ShortageItem.query.get_or_404(shortage_id)
        data = request.get_json()

        if 'quantityToOrder' in data:
            shortage.quantity_to_order = data['quantityToOrder']

        db.session.commit()
        return jsonify(shortage.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to update shortage', 'error': str(e)}), 500

@shortages_bp.route('/shortages/<string:shortage_id>', methods=['DELETE'])
def delete_shortage(shortage_id):
    try:
        shortage = ShortageItem.query.get_or_404(shortage_id)
        db.session.delete(shortage)
        db.session.commit()
        return '', 204
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to delete shortage', 'error': str(e)}), 500

@shortages_bp.route('/shortages', methods=['DELETE'])
def clear_shortages():
    try:
        ShortageItem.query.delete()
        db.session.commit()
        return jsonify({'message': 'All shortages cleared'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to clear shortages', 'error': str(e)}), 500
