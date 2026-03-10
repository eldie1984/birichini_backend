from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from enum import Enum

db = SQLAlchemy()

class UserRole(Enum):
    ADMIN = "admin"
    USER = "user"
    MODERATOR = "moderator"

# Product categories
class Category(Enum):
    PERRO = "perro"
    GATO = "gato"
    ACCESORIO = "accesorio"

# Location types
class Location(Enum):
    DEPOSITO = "deposito"
    LOCAL = "local"

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum(UserRole), default=UserRole.USER, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def has_role(self, role):
        return self.role == role
    
    def is_admin(self):
        return self.role == UserRole.ADMIN
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role.value,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }

class RevokedToken(db.Model):
    __tablename__ = 'revoked_tokens'

    id = db.Column(db.Integer, primary_key=True)
    jti = db.Column(db.String(120), unique=True, nullable=False)
    revoked_at = db.Column(db.DateTime, default=datetime.utcnow)


class Product(db.Model):
    __tablename__ = 'products'

    id = db.Column(db.String(36), primary_key=True)  # UUID string
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    category = db.Column(db.Enum(Category), nullable=True)
    supplier = db.Column(db.String(200), nullable=True)
    purchase_price = db.Column(db.Float, nullable=False)
    sale_price = db.Column(db.Float, nullable=False)
    stock_deposito = db.Column(db.Integer, default=0)
    stock_local = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    weight = db.Column(db.String(50), nullable=True)
    picture = db.Column(db.String(500), nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'category': self.category.value if self.category else None,
            'supplier': self.supplier,
            'purchasePrice': self.purchase_price,
            'salePrice': self.sale_price,
            'stockDeposito': self.stock_deposito,
            'stockLocal': self.stock_local,
            'createdAt': self.created_at.isoformat() if self.created_at else None,
            'weight': self.weight,
            'picture': self.picture
        }

    @staticmethod
    def from_dict(data):
        return Product(
            id=data.get('id'),
            name=data['name'],
            description=data.get('description', ''),
            category=Category(data['category']) if isinstance(data['category'], str) else data['category'],
            supplier=data.get('supplier'),
            purchase_price=data['purchasePrice'],
            sale_price=data['salePrice'],
            stock_deposito=data.get('stockDeposito', 0),
            stock_local=data.get('stockLocal', 0),
            weight=data.get('weight'),
            picture=data.get('picture')
        )


class Sale(db.Model):
    __tablename__ = 'sales'

    id = db.Column(db.String(36), primary_key=True)  # UUID string
    product_id = db.Column(db.String(36), db.ForeignKey('products.id'), nullable=False)
    product_name = db.Column(db.String(200), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    total = db.Column(db.Float, nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'productId': self.product_id,
            'productName': self.product_name,
            'quantity': self.quantity,
            'unitPrice': self.unit_price,
            'total': self.total,
            'date': self.date.isoformat() if self.date else None
        }


class InventoryMovement(db.Model):
    __tablename__ = 'inventory_movements'

    id = db.Column(db.String(36), primary_key=True)  # UUID string
    product_id = db.Column(db.String(36), db.ForeignKey('products.id'), nullable=False)
    product_name = db.Column(db.String(200), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    from_location = db.Column(db.Enum(Location), nullable=False)
    to_location = db.Column(db.Enum(Location), nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'productId': self.product_id,
            'productName': self.product_name,
            'quantity': self.quantity,
            'from': self.from_location.value,
            'to': self.to_location.value,
            'date': self.date.isoformat() if self.date else None
        }


class ShortageItem(db.Model):
    __tablename__ = 'shortage_items'

    id = db.Column(db.String(36), primary_key=True)  # UUID string
    product_id = db.Column(db.String(36), db.ForeignKey('products.id'), nullable=False)
    product_name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.Enum(Category), nullable=False)
    supplier = db.Column(db.String(200), nullable=True)
    quantity_to_order = db.Column(db.Integer, nullable=False)
    current_stock_local = db.Column(db.Integer, default=0)
    current_stock_deposito = db.Column(db.Integer, default=0)
    purchase_price = db.Column(db.Float, nullable=False)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'productId': self.product_id,
            'productName': self.product_name,
            'category': self.category.value,
            'supplier': self.supplier,
            'quantityToOrder': self.quantity_to_order,
            'currentStockLocal': self.current_stock_local,
            'currentStockDeposito': self.current_stock_deposito,
            'purchasePrice': self.purchase_price,
            'addedAt': self.added_at.isoformat() if self.added_at else None
        }
