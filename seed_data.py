from werkzeug.security import generate_password_hash
from app import create_app
from app.extensions import db
from app.models import Category, Order, Product, User, order_items

app = create_app()

with app.app_context():
    # 0. Users
    users = [
        User(username="diandra", email="dee_andra@example.com", password_hash=generate_password_hash("password123")),
        User(username="wayan", email="bli.wardhika@example.com", password_hash=generate_password_hash("password123")),
        User(username="mario", email="tumbelakamario@example.com", password_hash=generate_password_hash("password123")),
        User(username="melky", email="melky.patti@example.com", password_hash=generate_password_hash("password123")),
        User(username="devina", email="nonadevina@example.com", password_hash=generate_password_hash("password123")),
    ]
    db.session.add_all(users)
    db.session.flush()

    # 1. Categories
    fashion = Category(name="Fashion", description="Comfy and stylish outfits for daily activities")
    food = Category(name="Food & Beverages", description="Grab and go for a happy tummy")
    db.session.add_all([fashion, food])
    db.session.flush()

    # 2. Products
    pashmina = Product(category_id=fashion.id, name="Fleece Pashmina", price=235000, stock=30)
    chips = Product(category_id=food.id, name="Tempe Truffle Chips", price=40500, stock=85)
    yoghurt = Product(category_id=food.id, name="Shake-shake Protein Yoghurt", price=30000, stock=80)
    db.session.add_all([pashmina, chips, yoghurt])
    db.session.flush()

    # 3. Orders
    diandra = User.query.filter_by(username="diandra").first()
    wayan = User.query.filter_by(username="wayan").first()

    order_1 = Order(order_code="RVS-0001", user_id=diandra.id, total=346000, status="delivered")
    order_2 = Order(order_code="RVS-0002", user_id=wayan.id, total=100500, status="shipped")
    db.session.add_all([order_1, order_2])
    db.session.flush()

    # 4. Order items (many-to-many between orders and products)
    db.session.execute(
        order_items.insert(),
        [
            {"order_id": order_1.id, "product_id": pashmina.id, "quantity": 1, "price": 235000},
            {"order_id": order_1.id, "product_id": chips.id, "quantity": 2, "price": 40500},
            {"order_id": order_1.id, "product_id": yoghurt.id, "quantity": 1, "price": 30000},
            {"order_id": order_2.id, "product_id": chips.id, "quantity": 1, "price": 40500},
            {"order_id": order_2.id, "product_id": yoghurt.id, "quantity": 2, "price": 30000},
        ],
    )

    db.session.commit()
    print("Sample data inserted!")