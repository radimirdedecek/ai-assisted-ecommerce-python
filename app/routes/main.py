from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Product, Category

bp = Blueprint("main", __name__)


@bp.route("/")
@bp.route("/home")
def home():
    """Home page with featured products"""
    # Get featured products (first 8 products)
    featured_products = Product.query.limit(8).all()

    # Get all categories
    categories = Category.query.all()

    return render_template("home.html", featured_products=featured_products, categories=categories)


@bp.route("/about")
def about():
    """About page"""
    return render_template("about.html")


@bp.route("/contact")
def contact():
    """Contact page"""
    return render_template("contact.html")


@bp.route("/products")
def products():
    """Products listing page with filtering"""
    category_id = request.args.get("category", type=int)
    search_query = request.args.get("search", "")
    page = request.args.get("page", 1, type=int)
    per_page = 12

    # Build query
    query = Product.query

    # Filter by category
    if category_id:
        query = query.filter_by(category_id=category_id)

    # Filter by search query
    if search_query:
        query = query.filter(
            (Product.name.ilike(f"%{search_query}%")) | (Product.description.ilike(f"%{search_query}%"))
        )

    # Paginate results
    products = query.paginate(page=page, per_page=per_page, error_out=False)

    # Get all categories for filter sidebar
    categories = Category.query.all()

    return render_template(
        "products/list.html",
        products=products,
        categories=categories,
        category_id=category_id,
        search_query=search_query,
    )


@bp.route("/product/<int:product_id>")
def product_detail(product_id):
    """Product detail page"""
    product = Product.query.get_or_404(product_id)

    # Get related products (same category)
    related_products = (
        Product.query.filter(Product.category_id == product.category_id, Product.id != product.id).limit(4).all()
    )

    return render_template("products/detail.html", product=product, related_products=related_products)


@bp.route("/profile")
@login_required
def profile():
    """User profile page"""
    return render_template("profile.html")


@bp.route("/admin")
@login_required
def admin():
    """Admin dashboard"""
    if not current_user.is_admin:
        flash("Access denied. Admin privileges required.", "danger")
        return redirect(url_for("main.home"))

    # Get statistics for admin dashboard
    total_products = Product.query.count()
    total_categories = Category.query.count()
    # Note: We'll add order statistics later

    return render_template("admin/dashboard.html", total_products=total_products, total_categories=total_categories)
