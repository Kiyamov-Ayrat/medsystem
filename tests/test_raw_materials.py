from decimal import Decimal

from app.models.user_role import UserRole


async def create_raw_material(client, name="test"):
    data = {
        "name": name,
        "unit": "L",
        "min_stock": "0",
        "one_price": "0",
    }
    response = await client.post(
        "/api/v1/warehouse/raw-materials",
        json=data,
    )
    return response


async def test_create_raw_material(client, set_role):
    set_role(UserRole.OWNER)

    response = await create_raw_material(client)

    assert response.status_code == 201

    response_data = response.json()

    assert "id" in response_data
    assert response_data["name"] == "test"
    assert Decimal(response_data["current_stock"]) == 0


async def test_create_raw_material_duplicate(client, set_role):
    set_role(UserRole.OWNER)

    response1 = await create_raw_material(client)
    response2 = await create_raw_material(client)

    assert response1.status_code == 201
    assert response2.status_code == 409


async def test_get_raw_material_not_found(client, set_role):
    set_role(UserRole.OWNER)

    response = await client.get("/api/v1/warehouse/raw-materials/nonexistent")

    assert response.status_code == 404


async def test_get_raw_material(client, set_role):

    set_role(UserRole.OWNER)

    create_response = await create_raw_material(client)
    assert create_response.status_code == 201

    create_response_data = create_response.json()
    name = create_response_data["name"]

    owner_response = await client.get(f"/api/v1/warehouse/raw-materials/{name}")

    assert owner_response.status_code == 200
    owner_data = owner_response.json()
    assert "one_price" in owner_data
    assert Decimal(owner_data["one_price"]) == 0

    set_role(UserRole.STOREKEEPER)
    storekeeper_response = await client.get(f"/api/v1/warehouse/raw-materials/{name}")

    assert storekeeper_response.status_code == 200
    storekeeper_data = storekeeper_response.json()
    assert "one_price" not in storekeeper_data


async def test_get_list_raw_materials(client, set_role):
    set_role(UserRole.OWNER)

    create_response = await create_raw_material(client)
    assert create_response.status_code == 201

    owner_list_response = await client.get("/api/v1/warehouse/raw-materials")

    assert owner_list_response.status_code == 200
    assert "one_price" in owner_list_response.json()[0]

    set_role(UserRole.STOREKEEPER)

    storekeeper_list_response = await client.get("/api/v1/warehouse/raw-materials")

    assert storekeeper_list_response.status_code == 200
    assert "one_price" not in storekeeper_list_response.json()[0]


async def test_storekeeper_forbidden(client, set_role):
    set_role(UserRole.STOREKEEPER)

    response = await create_raw_material(client)

    assert response.status_code == 403


async def create_raw_material_store(client, name="test"):

    data = {
        "name": name,
        "unit": "L",
        "min_stock": "0",
    }
    response = await client.post(
        "/api/v1/warehouse/raw-materials/store",
        json=data,
    )
    return response


async def test_create_raw_material_store_none_price(client, set_role):
    set_role(UserRole.STOREKEEPER)

    create_response = await create_raw_material_store(client)
    assert create_response.status_code == 201

    create_response_data = create_response.json()
    name = create_response_data["name"]
    store_response = await client.get(f"/api/v1/warehouse/raw-materials/{name}")
    assert store_response.status_code == 200
    assert "one_price" not in store_response.json()

    set_role(UserRole.OWNER)
    owner_response = await client.get(f"/api/v1/warehouse/raw-materials/{name}")
    assert owner_response.status_code == 200
    assert owner_response.json()["one_price"] is None
