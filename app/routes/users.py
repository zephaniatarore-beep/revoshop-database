from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models import User

users_bp = Blueprint("users", __name__)


def user_to_dict(user):
    return {
        "id": str(user.id),
        "username": user.username,
        "email": user.email,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


@users_bp.route("/users/register", methods=["POST"])
def register_user():
    data = request.get_json()

    if not data or not all(key in data for key in ("username", "email", "password")):
        return jsonify({"error": "username, email, and password are required"}), 400

    user = User(
        username=data["username"],
        email=data["email"],
        password_hash=generate_password_hash(data["password"]),
    )
    db.session.add(user)
    db.session.commit()

    return jsonify(user_to_dict(user)), 201


@users_bp.route("/users/<uuid:user_id>", methods=["GET"])
def get_user(user_id):
    user = db.session.get(User, user_id)

    if user is None:
        return jsonify({"error": "User not found"}), 404

    return jsonify(user_to_dict(user))