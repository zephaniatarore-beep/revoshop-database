# RevoShop Database

RevoShop is a one-stop-shopping online store that has a wide-range of categories to provide the bare necessities of the customers, from food and beverages to personal care. No more confusion in shopping groceries or other things, for RevoShop online store is only one-click away.
This repository contains the complete RevoShop backend, running locally:
- **Checkpoint 1**: PostgreSQL database design
- **Checkpoint 2**: Flask + SQLAlchemy models and Flask-Migrate migrations
- **Checkpoint 3**: a full REST API for users, products, categories and orders, with validation, error handling, automated tests (pytest) and load testing (Locust)

## Features Implemented
- **Full CRUD** for products, categories and orders
- **User registration and login** with hashed passwords, which means passwords are never stored or returned in plain text
- **Many-to-many relationship** between orders and products through `order_items`, which also stores the quantity and the price at the same time of purchase
- **Data validation** on create and update (required fields, `price >= 0`, `stock >= 0`, valid UUIDs, existing category, unique category name, enough stock)
- **Error handling with `try/except`**: every database write is wrapped, and `db.session.rollback()` cancels the change if something fails
- **Deletion guards**:
  - a product cannot be deleted while it is part of an **active order** (`409 Conflict`)
  - a category cannot be deleted while it still has products (`409 Conflict`)
- **Stock management**: placing an order checks the stock and reduces it
- **Sensitive configuration in `.env`** (database URL, secret key, debug mode), read with `python-dotenv` and `os.getenv()`
- **Automated tests** for every Category endpoint (happy path and error cases)
- **Load test** simulating a shopping journey from 50 up to 200 users

## Schema Diagram
![ERD](screenshots/erd-revoshop.png)

## Tables
- **users** - customer accounts (username, email, hashed password, role)
- **categories** - product category
- **orders** - the order list (order code, user, total, status)
- **products** - the item list (price, stock, category)
- **order_items** - the products in each order, with quantity and price at purchase

## Tech Stack
- Python 3.14
- Flask, Flask-SQLAlchemy, Flask-Migrate
- PostgreSQL 19 (driver: psycopg 3) and pgAdmin 4
- pytest (automated testing)
- Locust (load testing)
- python-dotenv (environment variables)
- Postman (manual API testing)

## Project Structure
```
revoshop-database/
├── app/
│   ├── __init__.py        # create_app(): config, database, migrations, blueprints
│   ├── extensions.py      # db and migrate objects
│   ├── models.py          # User, Category, Product, Order, order_items (+ to_dict methods)
│   └── routes/
│       ├── users.py       # register, get user, login
│       ├── products.py    # product CRUD + validation + active order guard
│       ├── categories.py  # category CRUD
│       └── orders.py      # order CRUD + stock check
├── migrations/            # Flask-Migrate migration history
├── tests/
│   ├── conftest.py        # test app, test database and test client
│   └── test_categories.py # tests for every Category endpoint
├── screenshots/
├── config.py              # Config and TestConfig, read from .env
├── locustfile.py          # load test
├── pytest.ini
├── run.py                 # starts the app
├── seed_data.py           # inserts sample data
├── schema.sql, seed.sql, queries.sql   # Checkpoint 1 (kept for reference)
├── .env.example           # template for .env (safe to commit)
└── requirements.txt
```

## Prerequisites
- Python 3.14
- PostgreSQL 19
- pgAdmin 4
- Postman

## Setup
1. **Clone this repository**
   ```
   git clone https://github.com/zephaniatarore-beep/revoshop-database.git
   cd revoshop-database
   ```
2. **Create two databases in pgAdmin**: `revoshop_cp3_db` (for the app) and `revoshop_test_db` (for the tests)
3. **Create and activate a virtual environment**
   ```
   python -m venv venv
   venv\Scripts\Activate.ps1
   ```
4. **Install the dependencies**
   ```
   pip install -r requirements.txt
   ```
5. **Create a `.env` file** by copying `.env.example`, then fill in your own PostgreSQL password and a secret key
   ```
   copy .env.example .env
   ```
   ```
   DATABASE_URL=postgresql://postgres:your-password@localhost:5432/revoshop_cp3_db
   TEST_DATABASE_URL=postgresql://postgres:your-password@localhost:5432/revoshop_test_db
   SECRET_KEY=change-me
   DEBUG=True
   ```
   To generate a secret key: `python -c "import secrets; print(secrets.token_hex(32))"`
6. **Create all tables with the migrations**
   ```
   flask db upgrade
   ```
7. **Insert the sample data** (run once, on an empty database)
   ```
   python seed_data.py
   ```
8. **Run the app**
   ```
   flask run
   ```
   or `python run.py`. The app runs on `http://127.0.0.1:5000`
 
![Tables in pgAdmin](screenshots/pgadmin-tables.png)

## API Endpoints

### User Module
| Method | Endpoint | Description | Success | Errors |
|--------|----------|-------------|---------|--------|
| POST | `/users` | Register a new user (also available at `/users/register`) | 201 | 400, 409 |
| GET | `/users/<id>` | Get a user by id | 200 | 404 |
| POST | `/auth/login` | Log in with email and password | 200 | 400, 401 |
 
### Product Module
| Method | Endpoint | Description | Success | Errors |
|--------|----------|-------------|---------|--------|
| POST | `/products` | Create a new product | 201 | 400 |
| GET | `/products` | List all products | 200 | - |
| GET | `/products/<id>` | Get a specific product | 200 | 404 |
| PUT | `/products/<id>` | Update a product (any field) | 200 | 400, 404 |
| DELETE | `/products/<id>` | Delete a product (blocked if active orders exist) | 200 | 404, 409 |
 
### Category Module
| Method | Endpoint | Description | Success | Errors |
|--------|----------|-------------|---------|--------|
| POST | `/categories` | Create a new category | 201 | 400 |
| GET | `/categories` | List all categories | 200 | - |
| GET | `/categories/<id>` | Get a category along with its products | 200 | 404 |
| PUT | `/categories/<id>` | Update a category | 200 | 400, 404 |
| DELETE | `/categories/<id>` | Delete a category (blocked if it still has products) | 200 | 404, 409 |
 
### Order Module
| Method | Endpoint | Description | Success | Errors |
|--------|----------|-------------|---------|--------|
| POST | `/orders` | Place a new order for a user | 201 | 400 |
| GET | `/orders?user_id=<id>` | List all orders of a user | 200 | 400 |
| GET | `/orders/<id>` | View an order with its items and product details | 200 | 404 |
| PUT | `/orders/<id>` | Update the order status | 200 | 400, 404 |
| DELETE | `/orders/<id>` | Delete an order | 200 | 404 |
 
> **"Logged-in user" note:** as allowed in the brief, there is no token-based authentication yet. The client sends `user_id` in the request body (`POST /orders`) or as a query parameter (`GET /orders`).
 
### Example Request Bodies
 
`POST /products`
```json
{
  "name": "Grip Socks",
  "description": "Non-slip socks for pilates and barre",
  "price": 99000,
  "stock": 50,
  "category_id": "<category-uuid>"
}
```
 
`POST /orders`
```json
{
  "user_id": "<user-uuid>",
  "items": [
    {"product_id": "<product-uuid>", "quantity": 2}
  ]
}
```
 
`PUT /orders/<id>`
```json
{
  "status": "shipped"
}
```

## Design Decision
- **UUIDs** are used as the id of every table to keep ids hard to guess.
- **Active orders**: an order is considered active while its status is `pending`, `paid` or `shipped`. A product in an active order cannot be deleted. Orders that are `delivered` or `cancelled` are finished, but their history is still protected by the `ON DELETE RESTRICT` foreign key on `order_items.product_id`, so the API also answers `409` for those.
- **Price at purchase**: `order_items.price` stores the product price at the moment the order is placed, so later price changes do not alter old orders.
- **Order code**: generated automatically in the format `RVS-XXXXXXXX`.
- **Order status** must be one of: `pending`, `paid`, `shipped`, `delivered`, `cancelled`.

## Testing
 
### Automated tests (pytest)
The tests use a separate database (`TEST_DATABASE_URL`). The tables are created before each test and dropped after it, so the app data is never touched.
```
pytest -v
```
Every Category endpoint is tested with a happy path and error cases (not found, missing name, duplicate name, invalid JSON, category with products).
 
![pytest result](screenshots/pytest-passed.png)
 
### Load test (Locust)
`locustfile.py` simulates a sequential shopping journey: **GET all products → GET one product → POST a new order → GET the created order**. It starts with **50 users** and adds 50 more every 30 seconds up to **200 users**. Before the test starts, the stock of every product is raised so that orders do not fail because of empty stock.
 
1. Run the app: `python run.py`
2. In a second terminal: `locust`
3. Open `http://localhost:8089` and click **Start**
 
![Locust statistics](screenshots/locust-statistics.png)
 
![Locust charts](screenshots/locust-charts.png)
 
### Postman
A full product CRUD cycle, tested locally:
 
**POST /products** (create)
![Create product](screenshots/postman-create-product.png)
 
**GET /products/&lt;id&gt;** (fetch)
![Get product by id](screenshots/postman-get-product-by-id.png)
 
**PUT /products/&lt;id&gt;** (update)
![Update product](screenshots/postman-update-product.png)
 
**DELETE /products/&lt;id&gt;** (delete)
![Delete product](screenshots/postman-delete-product.png)
 
**GET /products**
![Get products](screenshots/postman-get-products.png)
 
**DELETE /products/&lt;id&gt; with active orders (409)**
![Delete product blocked](screenshots/postman-delete-product-active-orders.png)
 
**GET /categories/&lt;id&gt;** (with its products)
![Category with products](screenshots/postman-get-category-with-products.png)
 
**GET /products** (stock before the order: Fleece Pashmina 30, Tempe Truffle Chips 85)
![Stock before order](screenshots/postman-stock-before.png)

**POST /orders** (2 products: Fleece Pashmina × 2, Tempe Truffle Chips × 1, total 510,500)
![Create order](screenshots/postman-create-order.png)

**GET /products** (stock after the order: Fleece Pashmina 28, Tempe Truffle Chips 84)
![Stock after order](screenshots/postman-stock-after.png)
 
**POST /auth/login**
![Login](screenshots/postman-login.png)
 
## Migrations
The database schema is managed with Flask-Migrate:
 
| Revision | Description |
|----------|-------------|
| `52ad574f1088` | Create initial tables (users, categories, products, orders, order_items) |
| `6f70b2f0e92b` | Add `role` column to `users` (default `customer`) |
 
The `Category.products` relationship and the `to_dict()` methods added in Checkpoint 3 do not change any table, so no new migration was needed.
 
## Changes from Checkpoint 1
The original `schema.sql`, `seed.sql`, and `queries.sql` are kept in this repository for reference. Since Checkpoint 2, the schema is managed by Flask-Migrate instead, with these changes:
- `users.name` was replaced by `username`.
- `users.password_hash` was added.
- Every foreign key now has an `ON DELETE` rule.
- `users.role` was added through a separate migration.


## Changes from Checkpoint 2
- **Product routes now use the database.** The hardcoded product list was removed, and product ids are UUIDs instead of integers.
- **`to_dict()` methods** were added to the `Category`, `Product`, and `Order` models, used together with `jsonify()`.
- **`Category.products` relationship** was added, so a category can show its products (no new migration needed).
- **New endpoints:** product `POST` / `PUT` / `DELETE`, full Category CRUD, full Order CRUD, and `POST /auth/login`.
- **`POST /users`** was added as the main register endpoint (`/users/register` still works), and a duplicate username or email now returns `409`.
- **Validation and error handling:** every create/update validates its input, and every database write uses `try/except` with `db.session.rollback()`.
- **Sensitive config moved to `.env`:** `SECRET_KEY` and `DEBUG` (in addition to `DATABASE_URL`), with a `.env.example` template. `run.py` now reads debug mode from the config.
- **Testing setup:** `create_app()` accepts a config class, `TestConfig` uses a separate test database, and `pytest` + `locust` were added to `requirements.txt`.
- **Fresh database:** the app now uses `revoshop_cp3_db`, built from scratch with `flask db upgrade` to verify that all migrations still work.