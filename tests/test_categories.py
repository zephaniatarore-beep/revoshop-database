import uuid


def create_category(client, name="Fashion", description="Daily outfits"):
    response = client.post(
        "/categories",
        json={"name": name, "description": description},
    )
    return response.get_json()



# ------------------- GET /categories -------------------

def test_get_categories_returns_list(client):
    create_category(client, name="Fashion")
    create_category(client, name="Food & Beverages")

    response = client.get("/categories")

    assert response.status_code == 200
    assert len(response.get_json()) == 2


def test_get_categories_empty_list(client):
    response = client.get("/categories")

    assert response.status_code == 200
    assert response.get_json() == []


def test_get_categories_wrong_method_returns_405(client):
    response = client.patch("/categories")

    assert response.status_code == 405



# ------------------- GET /categories/<id> -------------------

def test_get_category_by_id_with_products(client):
    category = create_category(client)
    client.post(
        "/products",
        json={
            "name": "Grip Socks",
            "price": 99000,
            "stock": 10,
            "category_id": category["id"],
        },
    )

    response = client.get(f"/categories/{category['id']}")
    data = response.get_json()

    assert response.status_code == 200
    assert data["name"] == "Fashion"
    assert len(data["products"]) == 1
    assert data["products"][0]["name"] == "Grip Socks"



def test_get_category_not_found(client):
    response = client.get(f"/categories/{uuid.uuid4()}")

    assert response.status_code == 404
    assert response.get_json()["error"] == "Category not found"



# ------------------- POST /categories -------------------

def test_create_category_success(client):
    response = client.post(
        "/categories",
        json={"name": "Personal Care", "description": "Self care essentials"},
    )
    data = response.get_json()

    assert response.status_code == 201
    assert data["name"] == "Personal Care"
    assert "id" in data



def test_create_category_missing_name(client):
    response = client.post("/categories", json={"description": "No name"})

    assert response.status_code == 400
    assert response.get_json()["errors"]["name"] == "name is required"


def test_create_category_duplicate_name(client):
    create_category(client, name="Fashion")

    response = client.post("/categories", json={"name": "Fashion"})

    assert response.status_code == 400
    assert response.get_json()["errors"]["name"] == "Category name already exists"


def test_create_category_not_json(client):
    response = client.post("/categories", data="not json")

    assert response.status_code == 400
    assert response.get_json()["error"] == "Request body must be JSON"



# ------------------- PUT /categories/<id> -------------------

def test_update_category_success(client):
    category = create_category(client)

    response = client.put(
        f"/categories/{category['id']}",
        json={"description": "Comfy and stylish"},
    )

    assert response.status_code == 200
    assert response.get_json()["description"] == "Comfy and stylish"


def test_update_category_not_found(client):
    response = client.put(f"/categories/{uuid.uuid4()}", json={"name": "Ghost"})

    assert response.status_code == 404
    assert response.get_json()["error"] == "Category not found"


def test_update_category_empty_name(client):
    category = create_category(client)

    response = client.put(f"/categories/{category['id']}", json={"name": ""})

    assert response.status_code == 400
    assert response.get_json()["errors"]["name"] == "name is required"



# ------------------- DELETE /categories/<id> -------------------

def test_delete_category_success(client):
    category = create_category(client)

    response = client.delete(f"/categories/{category['id']}")

    assert response.status_code == 200
    assert response.get_json()["message"] == "Category deleted"
    assert client.get(f"/categories/{category['id']}").status_code == 404


def test_delete_category_not_found(client):
    response = client.delete(f"/categories/{uuid.uuid4()}")

    assert response.status_code == 404
    assert response.get_json()["error"] == "Category not found"


def test_delete_category_with_products_returns_409(client):
    category = create_category(client)
    client.post(
        "/products",
        json={
            "name": "Grip Socks",
            "price": 99000,
            "stock": 10,
            "category_id": category["id"],
        },
    )

    response = client.delete(f"/categories/{category['id']}")

    assert response.status_code == 409
    assert response.get_json()["error"] == "Cannot delete category that still has products"