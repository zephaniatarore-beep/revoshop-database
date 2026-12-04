from flask import Flask
from config import Config
from app.extensions import db



def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    # Check the database connection
    with app.app_context():
        db.session.execute(db.text("SELECT 1"))
        print("Database connected!")

    from app.routes.products import products_bp
    app.register_blueprint(products_bp)

    return app