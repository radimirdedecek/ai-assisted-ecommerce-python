from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Product, Category, CartItem
from app.forms import ProductForm

bp = Blueprint("products", __name__)


@bp.route("/products")
def list_products():
    """List all products with filtering and pagination"""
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
    """Display product details"""
    product = Product.query.get_or_404(product_id)

    # Get related products (same category)
    related_products = (
        Product.query.filter(Product.category_id == product.category_id, Product.id != product.id).limit(4).all()
    )

    # Check if product is in user's cart
    in_cart = False
    cart_quantity = 0
    if current_user.is_authenticated:
        cart_item = CartItem.query.filter_by(user_id=current_user.id, product_id=product.id).first()
        if cart_item:
            in_cart = True
            cart_quantity = cart_item.quantity

    return render_template(
        "products/detail.html",
        product=product,
        related_products=related_products,
        in_cart=in_cart,
        cart_quantity=cart_quantity,
    )


@bp.route("/product/<int:product_id>/add-to-cart", methods=["POST"])
@login_required
def add_to_cart(product_id):
    """Add product to cart"""
    product = Product.query.get_or_404(product_id)
    quantity = int(request.form.get("quantity", 1))

    if quantity <= 0:
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return jsonify({"success": False, "message": "Quantity must be at least 1."}), 400
        flash("Quantity must be at least 1.", "danger")
        return redirect(url_for("products.product_detail", product_id=product_id))

    if quantity > product.stock_quantity:
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return (
                jsonify({"success": False, "message": f"Only {product.stock_quantity} items available in stock."}),
                400,
            )
        flash(f"Only {product.stock_quantity} items available in stock.", "danger")
        return redirect(url_for("products.product_detail", product_id=product_id))

    # Check if product already in cart
    cart_item = CartItem.query.filter_by(user_id=current_user.id, product_id=product.id).first()

    if cart_item:
        # Update quantity
        new_quantity = cart_item.quantity + quantity
        if new_quantity > product.stock_quantity:
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return (
                    jsonify(
                        {"success": False, "message": f"Cannot add more than {product.stock_quantity} items total."}
                    ),
                    400,
                )
            flash(f"Cannot add more than {product.stock_quantity} items total.", "danger")
            return redirect(url_for("products.product_detail", product_id=product_id))

        cart_item.quantity = new_quantity
    else:
        # Create new cart item
        cart_item = CartItem(user_id=current_user.id, product_id=product.id, quantity=quantity)
        db.session.add(cart_item)

    db.session.commit()

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify(
            {
                "success": True,
                "message": f"{product.name} added to cart!",
                "cart_item_id": cart_item.id,
                "quantity": cart_item.quantity,
            }
        )

    flash(f"{product.name} added to cart!", "success")
    return redirect(url_for("products.product_detail", product_id=product_id))


@bp.route("/api/products")
def api_products():
    """API endpoint for products (for AJAX requests)"""
    category_id = request.args.get("category", type=int)
    search_query = request.args.get("search", "")
    limit = request.args.get("limit", 10, type=int)

    query = Product.query

    if category_id:
        query = query.filter_by(category_id=category_id)

    if search_query:
        query = query.filter(
            (Product.name.ilike(f"%{search_query}%")) | (Product.description.ilike(f"%{search_query}%"))
        )

    products = query.limit(limit).all()

    return jsonify(
        [
            {
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "price": p.price,
                "stock_quantity": p.stock_quantity,
                "image_url": p.image_url,
                "category_id": p.category_id,
            }
            for p in products
        ]
    )


# Admin routes for product management
@bp.route("/admin/products")
@login_required
def admin_products():
    """Admin product management page"""
    if not current_user.is_admin:
        flash("Access denied. Admin privileges required.", "danger")
        return redirect(url_for("main.home"))

    products = Product.query.all()
    categories = Category.query.all()

    return render_template("admin/products.html", products=products, categories=categories)


@bp.route("/admin/product/new", methods=["GET", "POST"])
@login_required
def admin_new_product():
    """Create new product"""
    if not current_user.is_admin:
        flash("Access denied. Admin privileges required.", "danger")
        return redirect(url_for("main.home"))

    form = ProductForm()
    form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]

    if form.validate_on_submit():
        product = Product(
            name=form.name.data,
            description=form.description.data,
            price=form.price.data,
            stock_quantity=form.stock_quantity.data,
            image_url=form.image_url.data,
            category_id=form.category_id.data,
        )

        db.session.add(product)
        db.session.commit()

        flash("Product created successfully!", "success")
        return redirect(url_for("products.admin_products"))

    return render_template("admin/product_form.html", form=form, title="Create New Product")


@bp.route("/admin/product/<int:product_id>/edit", methods=["GET", "POST"])
@login_required
def admin_edit_product(product_id):
    """Edit existing product"""
    if not current_user.is_admin:
        flash("Access denied. Admin privileges required.", "danger")
        return redirect(url_for("main.home"))

    product = Product.query.get_or_404(product_id)
    form = ProductForm(obj=product)
    form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]

    if form.validate_on_submit():
        product.name = form.name.data
        product.description = form.description.data
        product.price = form.price.data
        product.stock_quantity = form.stock_quantity.data
        product.image_url = form.image_url.data
        product.category_id = form.category_id.data

        db.session.commit()

        flash("Product updated successfully!", "success")
        return redirect(url_for("products.admin_products"))

    return render_template("admin/product_form.html", form=form, title="Edit Product", product=product)


@bp.route("/admin/product/<int:product_id>/delete", methods=["POST"])
@login_required
def admin_delete_product(product_id):
    """Delete product"""
    if not current_user.is_admin:
        flash("Access denied. Admin privileges required.", "danger")
        return redirect(url_for("main.home"))

    product = Product.query.get_or_404(product_id)

    # Check if product is in any orders or carts
    if product.order_items or product.cart_items:
        flash("Cannot delete product that is in orders or carts.", "danger")
        return redirect(url_for("products.admin_products"))

    db.session.delete(product)
    db.session.commit()

    flash("Product deleted successfully!", "success")
    return redirect(url_for("products.admin_products"))
