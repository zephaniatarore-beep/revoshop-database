# RevoShop Database

RevoShop is a one-stop-shopping online store that has a wide-range of categories to provide the bare necessities of the customers, from food and beverages to personal care. No more confusion in shopping groceries or other things, for RevoShop online store is only one-click away. This repository contains the PostgreSQL database design for RevoShop (Checkpoint 1) and the Flask application layer on top of it (Checkpoint 2): SQLAlchemy models for every table, Flask-Migrate migrations, and the first API routes.

## Schema Diagram
![ERD](screenshots/erd-revoshop.png)

## Tables
- **users** - customer accounts (username, email, hashed password, role)
- **categories** - product category
- **orders** - the order list
- **products** - the item list
- **order_items** - the products in each order, with quantity and price at purchase

## Tech Stack
- Python 3.14
- Flask, Flask-SQLAlchemy, Flask-Migrate
- PostgreSQL 19 (driver: psycopg 3)
- Postman for API testing

## Project Structure
```
revoshop-database/
├── app/
│   ├── __init__.py       # create_app(): config, database, migrations, routes
│   ├── extensions.py     # db and migrate objects
│   ├── models.py         # User, Category, Product, Order, order_items
│   └── routes/
│       ├── products.py   # hardcoded product routes
│       └── users.py      # register and get user routes
├── migrations/           # Flask-Migrate migration history
├── screenshots/
├── config.py             # reads DATABASE_URL from .env
├── run.py                # starts the app
├── seed_data.py          # inserts sample data
├── schema.sql, seed.sql, queries.sql   # Checkpoint 1 (kept for reference)
└── requirements.txt
```

## Prerequisites
- Python 3.14
- PostgreSQL 19
- pgAdmin 4
- Postman

## Setup
1. Clone this repository
2. Create a database named `revoshop_db` through pgAdmin

   ![revoshop_db in pgAdmin](screenshots/pgadmin-revoshop-db.png)

3. Create and activate a virtual environment
   ```
   python -m venv venv
   venv\Scripts\Activate.ps1
   ```
4. Install the dependencies
   ```
   pip install -r requirements.txt
   ```
5. Create a `.env` file in the project root
   ```
   DATABASE_URL=postgresql://postgres:<your-password>@localhost:5432/revoshop_db
   ```
6. Create all tables with the migrations
   ```
   flask db upgrade
   ```
7. Insert the sample data (run once, on an empty database)
   ```
   python seed_data.py
   ```
8. Run the app
   ```
   python run.py
   ```
   The app runs on `http://127.0.0.1:5000`
9. (Optional) Open the Query Tool on 'revoshop_db' and run 'queries.sql' to try the sample queries

## API Endpoints
| Method |       Endpoint      |            Description             | Success | Error |
|--------|---------------------|------------------------------------|---------|-------|
|  GET   |     `/products`     | List all products (hardcoded)      |   200   |   -   |
|  GET   |   `/products/<id>`  | Get one product by id (hardcoded)  |   200   |  404  |
|  POST  |  `/users/register`  | Create a new user                  |   201   |  400  |
|  GET   | `/users/<user_id>`  | Get a user by UUID                 |   200   |  404  |

Example request body for `POST /users/register`:
```json
{
   "username": "diandra",
   "email": "dee_andra@example.com",
   "password": "password123"
}
```
The password is hashed before it is saved, and it is never returned in the response.

### Postman Screenshots
**GET /products**
![GET products](screenshots/postman-get-products.png)

**GET /products/1**
![GET product by id](screenshots/postman-get-product-by-id.png)

**GET /products/99 (not found)**
![GET product not found](screenshots/postman-get-product-not-found.png)

**POST /users/register**
![Register user](screenshots/postman-register-user.png)

**GET `/users/<user_id>`**
![GET user by id](screenshots/postman-get-user-by-id.png)

**GET `/users/<user_id>` (not found)**
![GET user not found](screenshots/postman-get-user-not-found.png)

## Migrations
The database schema is managed with Flask-Migrate. The migration history:

|     Revision   |                                Description                               |
|----------------|--------------------------------------------------------------------------|
| `52ad574f1088` | Create initial tables (users, categories, products, orders, order_items) |
| `6f70b2f0e92b` | Add `role` column to `users` (default `customer`)                        |

The `role` column was added after users already existed. The existing rows were not affected, and every user got the default role `customer`:

![role column in pgAdmin](screenshots/pgadmin-users-role-column.png)

## Many-to-Many: Orders and Products
One order can have many products, and one product can be in many orders. This is modeled with the `order_items` association table (`db.Table()`), which also stores the `quantity` and `price` at purchase.

The `Order` model has a `products` relationship through `order_items`, with a backref `orders` on `Product`:
- `order.products` returns all products in an order
- `product.orders` returns all orders that contain a product

Sample data from `seed_data.py`: order `RVS-0001` has 3 products, and Tempe Truffle Chips appears in two orders.

![order_items many-to-many in pgAdmin](screenshots/pgadmin-order-items-many-to-many.png)

![relationship tested in flask shell](screenshots/flask-shell-relationship.png)

## Changes from Checkpoint 1
The original `schema.sql`, `seed.sql`, and `queries.sql` are kept in this repository for reference. In Checkpoint 2, the schema is managed by Flask-Migrate insteac, with these changes:
- `users.name` was replaced by `username`.
- `users.password_hash` was added.
- Every foreign key now has an `ON DELETE` rule
- `users.role` was added through a separate migration.

## Design Decision
- This repository uses UUID as the id for all tables (users, categories, orders, products, order_items) to keep it hard to guess.
- Stock defaults to 0, so a product added without stock is treated as out of stock instead of falsely available.
- Status defaults to 'pending', so every new order starts as unpaid until payment is confirmed.
- CHECK constraints prevent invalid values, such as negative prices, negative stock, or an order item with zero quantity.
- Each order has a unique `order_code` (e.g. `RVS-0001`), so order items can reference the right order even when one customer places many orders.
- Passwords are never stored as plain text. They are hashed with Werkzeug's `generate_password_hash` before saving.
- Foreign keys use `ON DELETE` rules: `order_items → orders` is `CASCADE` (an order's items are deleted with it), while `order_items → products`, `orders → users`, and `products → categories` are `RESTRICT` (a product, user, or a category that is still in use cannot be deleted).
- `POST /users/register` returns `201 Created`, the standard status code for a newly created resource.
- The app uses the application factory pattern: `db` and `migrate` are created in `extensions.py` and connected with `db.init_app(app)`, which works the same as `db = SQLAlchemy(app)`.
- The `products` relationship is `viewonly=True`, because `order_items` also needs `quantity` and `price`. New order items are inserted directly into `order_items`.
- The database password is stored in `.env`, which is listed in `.gitignore` and never pushed to GitHub.