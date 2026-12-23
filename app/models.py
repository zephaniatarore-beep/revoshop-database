import uuid

from sqlalchemy.dialects.postgresql import UUID

from app.extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, server_default="customer")
    created_at = db.Column(db.DateTime, server_default=db.func.now())


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "name": self.name,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

class Product(db.Model):
    __tablename__ = "products"
    __table_args__ = (
        db.CheckConstraint("price >= 0", name="ck_products_price"),
        db.CheckConstraint("stock >= 0", name="ck_products_stock"),
    )

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    category_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey("categories.id", ondelete="RESTRICT"),
        nullable=False
    )

    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Numeric(12, 2), nullable=False)
    stock = db.Column(db.Integer, nullable=False, server_default="0")
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    category = db.relationship("Category", backref="products")

    def to_dict(self):
        return {
            "id": str(self.id),
            "category_id": str(self.category_id),
            "name": self.name,
            "description": self.description,
            "price": float(self.price),
            "stock": self.stock,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

class Order(db.Model):
    __tablename__ = "orders"
    __table_args__ = (
        db.CheckConstraint("total >= 0", name="ck_orders_total"),
    )

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_code = db.Column(db.String(20), unique=True, nullable=False)
    user_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False
    )
    total = db.Column(db.Numeric(12, 2), nullable=False)
    status = db.Column(db.String(20), nullable=False, server_default="pending")
    ordered_at = db.Column(db.DateTime, server_default=db.func.now())
    products = db.relationship(
        "Product",
        secondary="order_items",
        backref="orders",
        viewonly=True,
    )

    def to_dict(self, include_items=False):
        result = {
            "id": str(self.id),
            "order_code": self.order_code,
            "user_id": str(self.user_id),
            "total": float(self.total),
            "status": self.status,
            "ordered_at": self.ordered_at.isoformat() if self.ordered_at else None,
        }

        if include_items:
            rows = db.session.execute(
                db.select(order_items.c.quantity, order_items.c.price, Product)
                .join(Product, Product.id == order_items.c.product_id)
                .where(order_items.c.order_id == self.id)
            ).all()
            result["items"] = [
                {
                    "product": product.to_dict(),
                    "quantity": quantity,
                    "price": float(price),
                    "subtotal": float(price * quantity),
                }
                for quantity, price, product in rows
            ]

        return result

order_items = db.Table(
    "order_items",
    db.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
    db.Column(
        "order_id",
        UUID(as_uuid=True),
        db.ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
    ),
    db.Column(
        "product_id",
        UUID(as_uuid=True),
        db.ForeignKey("products.id", ondelete="RESTRICT"),
        nullable=False,
    ),
    db.Column("quantity", db.Integer, nullable=False),
    db.Column("price", db.Numeric(12, 2), nullable=False),
    db.CheckConstraint("quantity > 0", name="ck_order_items_quantity"),
    db.CheckConstraint("price >= 0", name="ck_order_items_price"),
)