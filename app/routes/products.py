import uuid

from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models import Category, Order, Product, order_items

products_bp = Blueprint("products", __name__)

ACTIVE_ORDER_STATUSES = ("pending", "paid", "shipped")

def validate_product_data(data, partial=False):
    errors = {}

    for field in ("name", "price", "category_id"):
        if (not partial or field in data) and data.get(field) in (None, ""):
            errors[field] = f"{field} is required"

    if "name" in data and not str(data["name"]).strip():
        errors["name"] = "name cannot be empty"

    if "price" in data:
        price = data["price"]
        if isinstance(price, bool) or not isinstance(price, (int, float)) or price < 0:
            errors["price"] = "price must be a number >= 0"

    if "stock" in data:
        stock = data["stock"]
        if isinstance(stock, bool) or not isinstance(stock, int) or stock < 0:
            errors["stock"] = "stock must be a whole number >= 0"

    if data.get("category_id"):
        try:
            category_id = uuid.UUID(str(data["category_id"]))
        except ValueError:
            errors["category_id"] = "category_id must be a valid UUID"
        else:
            if db.session.get(Category, category_id) is None:
                errors["category_id"] = "Category not found"

    return errors

@products_bp.route("/products", methods=["GET"])
def get_products():
    products = Product.query.all()
    return jsonify([product.to_dict() for product in products]), 200

@products_bp.route("/products/<uuid:product_id>", methods=["GET"])
def get_product(product_id):
    product = db.session.get(Product, product_id)

    if product is None:
        return jsonify({"error": "Product not found"}), 404

    return jsonify(product.to_dict()), 200

@products_bp.route("/products", methods=["POST"])
def create_product():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    errors = validate_product_data(data)
    if errors:
        return jsonify({"errors": errors}), 400

    try:
        product = Product(
            name=data["name"].strip(),
            description=data.get("description"),
            price=data["price"],
            stock=data.get("stock", 0),
            category_id=uuid.UUID(str(data["category_id"])),
        )
        db.session.add(product)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to create product"}), 500

    return jsonify(product.to_dict()), 201

@products_bp.route("/products/<uuid:product_id>", methods=["PUT"])
def update_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Product not found"}), 404

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    errors = validate_product_data(data, partial=True)
    if errors:
        return jsonify({"errors": errors}), 400

    try:
        if "name" in data:
            product.name = data["name"].strip()
        if "description" in data:
            product.description = data["description"]
        if "price" in data:
            product.price = data["price"]
        if "stock" in data:
            product.stock = data["stock"]
        if "category_id" in data:
            product.category_id = uuid.UUID(str(data["category_id"]))
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to update product"}), 500

    return jsonify(product.to_dict()), 200

@products_bp.route("/products/<uuid:product_id>", methods=["DELETE"])
def delete_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Product not found"}), 404

    active_orders = (
        db.session.query(Order)
        .join(order_items, Order.id == order_items.c.order_id)
        .filter(
            order_items.c.product_id == product.id,
            Order.status.in_(ACTIVE_ORDER_STATUSES),
        )
        .count()
    )
    if active_orders > 0:
        return jsonify({"error": "Cannot delete product with active orders"}), 409

    try:
        db.session.delete(product)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Product is part of past orders and cannot be deleted"}), 409

    return jsonify({"message": "Product deleted"}), 200