from flask import Flask
from config import Config
from app.extensions import db, migrate



def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)

    from app import models #noqa: F401 (so Flask-Migrate can see the models)

    # Check the database connection
    with app.app_context():
        db.session.execute(db.text("SELECT 1"))
        print("Database connected!")

    from app.routes.products import products_bp
    app.register_blueprint(products_bp)
    
    from app.routes.users import users_bp
    app.register_blueprint(users_bp)

    from app.routes.categories import categories_bp
    app.register_blueprint(categories_bp)

    from app.routes.orders import orders_bp
    app.register_blueprint(orders_bp)

    return app