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
