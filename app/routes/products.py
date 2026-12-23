import uuid

from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models import Category, Product

products_bp = Blueprint("products", __name__)

def validate_product_data(data, partial=False):
    errors = {}

    if not partial:
        for field in ("name", "price", "category_id"):
            if data.get(field) in (None, ""):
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