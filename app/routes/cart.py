from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import CartItem, Product

bp = Blueprint("cart", __name__)


@bp.route("/cart")
@login_required
def view_cart():
    """View shopping cart"""
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()

    # Calculate total
    total = sum(item.subtotal for item in cart_items)

    return render_template("cart/view.html", cart_items=cart_items, total=total)


@bp.route("/cart/add/<int:product_id>", methods=["POST"])
@login_required
def add_to_cart(product_id):
    """Add product to cart"""
    product = Product.query.get_or_404(product_id)
    quantity = int(request.form.get("quantity", 1))

    if quantity <= 0:
        flash("Quantity must be at least 1.", "danger")
        return redirect(url_for("products.product_detail", product_id=product_id))

    if quantity > product.stock_quantity:
        flash(f"Only {product.stock_quantity} items available in stock.", "danger")
        return redirect(url_for("products.product_detail", product_id=product_id))

    # Check if product already in cart
    cart_item = CartItem.query.filter_by(user_id=current_user.id, product_id=product.id).first()

    if cart_item:
        # Update quantity
        new_quantity = cart_item.quantity + quantity
        if new_quantity > product.stock_quantity:
            flash(f"Cannot add more than {product.stock_quantity} items total.", "danger")
            return redirect(url_for("products.product_detail", product_id=product_id))

        cart_item.quantity = new_quantity
    else:
        # Create new cart item
        cart_item = CartItem(user_id=current_user.id, product_id=product.id, quantity=quantity)
        db.session.add(cart_item)

    db.session.commit()
    flash(f"{product.name} added to cart!", "success")

    return redirect(url_for("cart.view_cart"))


@bp.route("/cart/update/<int:cart_item_id>", methods=["POST"])
@login_required
def update_cart_item(cart_item_id):
    """Update cart item quantity"""
    cart_item = CartItem.query.get_or_404(cart_item_id)

    # Ensure user owns this cart item
    if cart_item.user_id != current_user.id:
        flash("Access denied.", "danger")
        return redirect(url_for("cart.view_cart"))

    quantity = int(request.form.get("quantity", 1))

    if quantity <= 0:
        # Remove item from cart
        db.session.delete(cart_item)
        db.session.commit()
        flash(f"{cart_item.product.name} removed from cart.", "info")
    else:
        if quantity > cart_item.product.stock_quantity:
            flash(f"Only {cart_item.product.stock_quantity} items available in stock.", "danger")
            return redirect(url_for("cart.view_cart"))

        cart_item.quantity = quantity
        db.session.commit()
        flash(f"{cart_item.product.name} quantity updated.", "success")

    return redirect(url_for("cart.view_cart"))


@bp.route("/cart/remove/<int:cart_item_id>", methods=["POST"])
@login_required
def remove_cart_item(cart_item_id):
    """Remove item from cart"""
    cart_item = CartItem.query.get_or_404(cart_item_id)

    # Ensure user owns this cart item
    if cart_item.user_id != current_user.id:
        flash("Access denied.", "danger")
        return redirect(url_for("cart.view_cart"))

    db.session.delete(cart_item)
    db.session.commit()

    flash(f"{cart_item.product.name} removed from cart.", "info")
    return redirect(url_for("cart.view_cart"))


@bp.route("/cart/clear", methods=["POST"])
@login_required
def clear_cart():
    """Clear all items from cart"""
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()

    for cart_item in cart_items:
        db.session.delete(cart_item)

    db.session.commit()

    flash("Cart cleared.", "info")
    return redirect(url_for("cart.view_cart"))


@bp.route("/api/cart")
@login_required
def api_cart():
    """API endpoint for cart (for AJAX requests)"""
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()

    return jsonify(
        {
            "items": [
                {
                    "id": item.id,
                    "product_id": item.product_id,
                    "product_name": item.product.name,
                    "quantity": item.quantity,
                    "price": item.product.price,
                    "subtotal": item.subtotal,
                    "image_url": item.product.image_url,
                }
                for item in cart_items
            ],
            "total": sum(item.subtotal for item in cart_items),
            "item_count": len(cart_items),
        }
    )


@bp.route("/api/cart/count")
@login_required
def get_cart_count():
    """API endpoint to get cart item count"""
    cart_count = CartItem.query.filter_by(user_id=current_user.id).count()
    return jsonify({"count": cart_count})


@bp.route("/cart/checkout")
@login_required
def checkout():
    """Checkout page"""
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()

    if not cart_items:
        flash("Your cart is empty.", "warning")
        return redirect(url_for("cart.view_cart"))

    # Check stock availability
    out_of_stock_items = []
    for item in cart_items:
        if item.quantity > item.product.stock_quantity:
            out_of_stock_items.append(
                {"product": item.product.name, "available": item.product.stock_quantity, "requested": item.quantity}
            )

    if out_of_stock_items:
        for item in out_of_stock_items:
            flash(f'{item["product"]}: Only {item["available"]} available (requested {item["requested"]}).', "danger")
        return redirect(url_for("cart.view_cart"))

    # Calculate total
    total = sum(item.subtotal for item in cart_items)

    return render_template("cart/checkout.html", cart_items=cart_items, total=total)
