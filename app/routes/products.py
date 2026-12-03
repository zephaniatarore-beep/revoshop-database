from flask import Blueprint, jsonify

products_bp = Blueprint("products", __name__)

# Hardcoded product data (warm-up, no database yet)
products = [
    {"id": 1, "name": "Fleece Pashmina", "category": "Fashion", "price": 235000, "stock": 30},
    {"id": 2, "name": "Grip Socks", "category": "Fashion", "price": 99000, "stock": 50},
    {"id": 3, "name": "Chunky-bites Frozen Banana", "category": "Food & Beverages", "price": 119000, "stock": 25},
    {"id": 4, "name": "Shake-shake Protein Yoghurt", "category": "Food & Beverages", "price": 30000, "stock": 80},
    {"id": 5, "name": "Tempe Truffle Chips", "category": "Food & Beverages", "price": 40500, "stock": 85},
    {"id": 6, "name": "Sunshield Mist", "category": "Personal Care", "price": 315000, "stock": 50},
    {"id": 7, "name": "Gel Facial Wash", "category": "Personal Care", "price": 94900, "stock": 50},
    {"id": 8, "name": "Smartphone Cooling Fan", "category": "Computers & Gadgets", "price": 176300, "stock": 15},
]


@products_bp.route("/products", methods=["GET"])
def get_products():
    return jsonify(products)


@products_bp.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    for product in products:
        if product["id"] == product_id:
            return jsonify(product)
    return jsonify({"error": "Product not found"}), 404