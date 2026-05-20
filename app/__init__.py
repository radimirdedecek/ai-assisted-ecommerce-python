from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
import os

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()
bcrypt = Bcrypt()


def create_app():
    """Create and configure the Flask application"""
    app = Flask(__name__)

    # Configuration
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///ecommerce.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)

    # Configure login manager
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "info"

    # Register blueprints
    from app.routes import main, auth, products, cart, orders

    app.register_blueprint(main.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(products.bp)
    app.register_blueprint(cart.bp)
    app.register_blueprint(orders.bp)

    # Create database tables
    with app.app_context():
        db.create_all()

        # Add sample data if database is empty
        from app.models import Product, Category

        if Product.query.count() == 0:
            add_sample_data()

    return app


def add_sample_data():
    """Add sample products and categories to the database"""
    from app.models import Product, Category, db

    # Create categories
    categories = [
        Category(name="Electronics", description="Latest gadgets and electronics"),
        Category(name="Clothing", description="Fashion and apparel"),
        Category(name="Books", description="Books and literature"),
        Category(name="Home & Garden", description="Home improvement and garden supplies"),
    ]

    for category in categories:
        db.session.add(category)

    db.session.commit()

    # Create sample products
    products = [
        Product(
            name="Smartphone X",
            description="Latest smartphone with advanced features",
            price=699.99,
            stock_quantity=50,
            category_id=1,
            image_url="/static/images/smartphone.jpg",
        ),
        Product(
            name="Laptop Pro",
            description="High-performance laptop for professionals",
            price=1299.99,
            stock_quantity=30,
            category_id=1,
            image_url="/static/images/laptop.jpg",
        ),
        Product(
            name="T-Shirt",
            description="Comfortable cotton t-shirt",
            price=19.99,
            stock_quantity=100,
            category_id=2,
            image_url="/static/images/tshirt.jpg",
        ),
        Product(
            name="Python Programming Book",
            description="Comprehensive guide to Python programming",
            price=39.99,
            stock_quantity=75,
            category_id=3,
            image_url="/static/images/python_book.jpg",
        ),
        Product(
            name="Garden Tool Set",
            description="Complete set of gardening tools",
            price=89.99,
            stock_quantity=40,
            category_id=4,
            image_url="/static/images/garden_tools.jpg",
        ),
    ]

    for product in products:
        db.session.add(product)

    db.session.commit()
