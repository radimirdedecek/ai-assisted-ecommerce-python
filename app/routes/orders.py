from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from datetime import datetime
import random
import string
from app import db
from app.models import Order, OrderItem, CartItem, Product

bp = Blueprint("orders", __name__)


def generate_order_number():
    """Generate unique order number"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_str = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"ORD-{timestamp}-{random_str}"


@bp.route("/orders")
@login_required
def list_orders():
    """List user's orders"""
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template("orders/list.html", orders=orders)


@bp.route("/order/<int:order_id>")
@login_required
def order_detail(order_id):
    """View order details"""
    order = Order.query.get_or_404(order_id)

    # Ensure user owns this order
    if order.user_id != current_user.id and not current_user.is_admin:
        flash("Access denied.", "danger")
        return redirect(url_for("orders.list_orders"))

    return render_template("orders/detail.html", order=order)


@bp.route("/order/create", methods=["POST"])
@login_required
def create_order():
    """Create new order from cart"""
    # Get cart items
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()

    if not cart_items:
        flash("Your cart is empty.", "warning")
        return redirect(url_for("cart.view_cart"))

    # Validate stock and calculate total
    total_amount = 0
    order_items_data = []

    for cart_item in cart_items:
        product = cart_item.product

        if cart_item.quantity > product.stock_quantity:
            flash(
                f"{product.name}: Only {product.stock_quantity} available (requested {cart_item.quantity}).", "danger"
            )
            return redirect(url_for("cart.view_cart"))

        subtotal = product.price * cart_item.quantity
        total_amount += subtotal

        order_items_data.append(
            {"product": product, "quantity": cart_item.quantity, "price_at_time": product.price, "subtotal": subtotal}
        )

    # Get shipping and billing addresses from form
    shipping_address = request.form.get("shipping_address", "").strip()
    billing_address = request.form.get("billing_address", "").strip()
    payment_method = request.form.get("payment_method", "credit_card")

    if not shipping_address:
        flash("Shipping address is required.", "danger")
        return redirect(url_for("cart.checkout"))

    if not billing_address:
        billing_address = shipping_address  # Use shipping address as billing address if not provided

    # Create order
    order = Order(
        order_number=generate_order_number(),
        user_id=current_user.id,
        total_amount=total_amount,
        shipping_address=shipping_address,
        billing_address=billing_address,
        payment_method=payment_method,
        status="pending",
        payment_status="pending",
    )

    db.session.add(order)
    db.session.flush()  # Get order ID

    # Create order items and update product stock
    for item_data in order_items_data:
        order_item = OrderItem(
            order_id=order.id,
            product_id=item_data["product"].id,
            quantity=item_data["quantity"],
            price_at_time=item_data["price_at_time"],
            subtotal=item_data["subtotal"],
        )
        db.session.add(order_item)

        # Update product stock
        item_data["product"].stock_quantity -= item_data["quantity"]

    # Clear cart
    CartItem.query.filter_by(user_id=current_user.id).delete()

    db.session.commit()

    flash(f"Order #{order.order_number} created successfully!", "success")
    return redirect(url_for("orders.order_detail", order_id=order.id))


@bp.route("/order/<int:order_id>/cancel", methods=["POST"])
@login_required
def cancel_order(order_id):
    """Cancel order"""
    order = Order.query.get_or_404(order_id)

    # Ensure user owns this order or is admin
    if order.user_id != current_user.id and not current_user.is_admin:
        flash("Access denied.", "danger")
        return redirect(url_for("orders.list_orders"))

    # Only allow cancellation for pending or processing orders
    if order.status not in ["pending", "processing"]:
        flash(f"Cannot cancel order with status: {order.status}", "danger")
        return redirect(url_for("orders.order_detail", order_id=order_id))

    # Return products to stock
    for order_item in order.items:
        product = order_item.product
        product.stock_quantity += order_item.quantity

    # Update order status
    order.status = "cancelled"
    order.payment_status = "refunded" if order.payment_status == "paid" else "cancelled"

    db.session.commit()

    flash(f"Order #{order.order_number} has been cancelled.", "success")
    return redirect(url_for("orders.order_detail", order_id=order_id))


@bp.route("/api/orders")
@login_required
def api_orders():
    """API endpoint for orders (for AJAX requests)"""
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()

    return jsonify(
        [
            {
                "id": order.id,
                "order_number": order.order_number,
                "total_amount": order.total_amount,
                "status": order.status,
                "payment_status": order.payment_status,
                "created_at": order.created_at.isoformat(),
                "item_count": len(order.items),
            }
            for order in orders
        ]
    )


# Admin routes for order management
@bp.route("/admin/orders")
@login_required
def admin_orders():
    """Admin order management page"""
    if not current_user.is_admin:
        flash("Access denied. Admin privileges required.", "danger")
        return redirect(url_for("main.home"))

    status_filter = request.args.get("status", "")
    page = request.args.get("page", 1, type=int)
    per_page = 20

    query = Order.query

    if status_filter:
        query = query.filter_by(status=status_filter)

    orders = query.order_by(Order.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)

    return render_template("admin/orders.html", orders=orders, status_filter=status_filter)


@bp.route("/admin/order/<int:order_id>/update-status", methods=["POST"])
@login_required
def admin_update_order_status(order_id):
    """Update order status (admin only)"""
    if not current_user.is_admin:
        flash("Access denied. Admin privileges required.", "danger")
        return redirect(url_for("main.home"))

    order = Order.query.get_or_404(order_id)
    new_status = request.form.get("status", "").strip()
    new_payment_status = request.form.get("payment_status", "").strip()

    valid_statuses = ["pending", "processing", "shipped", "delivered", "cancelled"]
    valid_payment_statuses = ["pending", "paid", "failed", "refunded"]

    if new_status and new_status in valid_statuses:
        order.status = new_status

    if new_payment_status and new_payment_status in valid_payment_statuses:
        order.payment_status = new_payment_status

    db.session.commit()

    flash(f"Order #{order.order_number} status updated.", "success")
    return redirect(url_for("orders.admin_orders"))


@bp.route("/admin/order/<int:order_id>/delete", methods=["POST"])
@login_required
def admin_delete_order(order_id):
    """Delete order (admin only)"""
    if not current_user.is_admin:
        flash("Access denied. Admin privileges required.", "danger")
        return redirect(url_for("main.home"))

    order = Order.query.get_or_404(order_id)

    # Only allow deletion of cancelled orders
    if order.status != "cancelled":
        flash("Only cancelled orders can be deleted.", "danger")
        return redirect(url_for("orders.admin_orders"))

    # Delete order items first
    OrderItem.query.filter_by(order_id=order.id).delete()

    # Delete order
    db.session.delete(order)
    db.session.commit()

    flash(f"Order #{order.order_number} has been deleted.", "success")
    return redirect(url_for("orders.admin_orders"))
