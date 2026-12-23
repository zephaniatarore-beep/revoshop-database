from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models import Category

categories_bp = Blueprint("categories", __name__)

def validate_category_data(data, partial=False, current_id=None):
    errors = {}
    name = data.get("name")

    if not partial or "name" in data:
        if not isinstance(name, str) or not name.strip():
            errors["name"] = "name is required"
        else:
            existing = Category.query.filter_by(name=name.strip()).first()
            if existing and existing.id != current_id:
                errors["name"] = "Category name already exists"

    return errors

@categories_bp.route("/categories", methods=["GET"])
def get_categories():
    categories = Category.query.all()
    return jsonify([category.to_dict() for category in categories]), 200

@categories_bp.route("/categories/<uuid:category_id>", methods=["GET"])
def get_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "Category not found"}), 404

    result = category.to_dict()
    result["products"] = [product.to_dict() for product in category.products]
    return jsonify(result), 200


@categories_bp.route("/categories", methods=["POST"])
def create_category():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    errors = validate_category_data(data)
    if errors:
        return jsonify({"errors": errors}), 400

    try:
        category = Category(
            name=data["name"].strip(),
            description=data.get("description"),
        )
        db.session.add(category)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to create category"}), 500

    return jsonify(category.to_dict()), 201


@categories_bp.route("/categories/<uuid:category_id>", methods=["PUT"])
def update_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "Category not found"}), 404

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    errors = validate_category_data(data, partial=True, current_id=category_id)
    if errors:
        return jsonify({"errors": errors}), 400

    try:
        if "name" in data:
            category.name = data["name"].strip()
        if "description" in data:
            category.description = data["description"]
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to update category"}), 500

    return jsonify(category.to_dict()), 200


@categories_bp.route("/categories/<uuid:category_id>", methods=["DELETE"])
def delete_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "Category not found"}), 404

    if category.products:
        return jsonify({"error": "Cannot delete category that still has products"}), 409

    try:
        db.session.delete(category)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to delete category"}), 500

    return jsonify({"message": "Category deleted"}), 200