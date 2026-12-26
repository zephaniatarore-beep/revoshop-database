import uuid

from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models import Order, Product, User, order_items

orders_bp = Blueprint("orders", __name__)

ORDER_STATUSES = ("pending", "paid", "shipped", "delivered", "cancelled")


def parse_uuid(value):
    try:
        return uuid.UUID(str(value))
    except ValueError:
        return None


@orders_bp.route("/orders", methods=["POST"])
def create_order():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    user_id = parse_uuid(data.get("user_id"))
    if user_id is None or db.session.get(User, user_id) is None:
        return jsonify({"error": "A valid user_id is required"}), 400

    items = data.get("items")
    if not isinstance(items, list) or len(items) == 0:
        return jsonify({"error": "items must be a non-empty list"}), 400

    order_lines = []
    total = 0
    for item in items:
        if not isinstance(item, dict):
            return jsonify({"error": "Each item must be an object with product_id and quantity"}), 400
        
        product_id = parse_uuid(item.get("product_id"))
        product = db.session.get(Product, product_id) if product_id else None
        if product is None:
            return jsonify({"error": f"Product not found: {item.get('product_id')}"}), 400

        quantity = item.get("quantity")
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            return jsonify({"error": "quantity must be a whole number > 0"}), 400

        if product.stock < quantity:
            return jsonify({"error": f"Not enough stock for {product.name}"}), 400

        order_lines.append((product, quantity))
        total += product.price * quantity

    try:
        order = Order(
            order_code=f"RVS-{uuid.uuid4().hex[:8].upper()}",
            user_id=user_id,
            total=total,
            status="pending",
        )
        db.session.add(order)
        db.session.flush()

        for product, quantity in order_lines:
            db.session.execute(
                order_items.insert().values(
                    id=uuid.uuid4(),
                    order_id=order.id,
                    product_id=product.id,
                    quantity=quantity,
                    price=product.price,
                )
            )
            product.stock -= quantity

        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to create order"}), 500

    return jsonify(order.to_dict(include_items=True)), 201


@orders_bp.route("/orders", methods=["GET"])
def get_orders():
    user_id = parse_uuid(request.args.get("user_id"))
    if user_id is None:
        return jsonify({"error": "A valid user_id query parameter is required"}), 400

    orders = Order.query.filter_by(user_id=user_id).order_by(Order.ordered_at.desc()).all()
    return jsonify([order.to_dict() for order in orders]), 200


@orders_bp.route("/orders/<uuid:order_id>", methods=["GET"])
def get_order(order_id):
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": "Order not found"}), 404

    return jsonify(order.to_dict(include_items=True)), 200


@orders_bp.route("/orders/<uuid:order_id>", methods=["PUT"])
def update_order(order_id):
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": "Order not found"}), 404

    data = request.get_json(silent=True)
    if not data or data.get("status") not in ORDER_STATUSES:
        return jsonify({"error": f"status must be one of: {', '.join(ORDER_STATUSES)}"}), 400

    try:
        order.status = data["status"]
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to update order"}), 500

    return jsonify(order.to_dict()), 200


@orders_bp.route("/orders/<uuid:order_id>", methods=["DELETE"])
def delete_order(order_id):
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": "Order not found"}), 404

    try:
        db.session.execute(order_items.delete().where(order_items.c.order_id == order.id))
        db.session.delete(order)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to delete order"}), 500

    return jsonify({"message": "Order deleted"}), 200