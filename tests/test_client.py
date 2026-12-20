import pytest

from app.models.user_role import UserRole


async def create_client(client, organization_name="organization_test"):
    data = {
        "organization_name": organization_name,
        "director_name": "director_test",
        "address": "address_test",
        "phone": "+0000000",
        "agreements": "agreements_test",
        "comment": "comments_test",
    }

    response = await client.post(
        "/api/v1/crm/clients",
        json=data,
    )
    return response


async def test_create_client(client, set_role):
    set_role(UserRole.OWNER)

    response = await create_client(client)

    assert response.status_code == 201

    response_data = response.json()

    assert "id" in response_data
    assert response_data["organization_name"] == "organization_test"


async def test_create_client_duplicate(client, set_role):
    set_role(UserRole.OWNER)

    response1 = await create_client(client)
    response2 = await create_client(client)

    assert response1.status_code == 201
    assert response2.status_code == 409


async def test_create_client_forbidden(client, set_role):
    set_role(UserRole.STOREKEEPER)

    response = await create_client(client)
    assert response.status_code == 403


async def test_search(client, set_role):
    set_role(UserRole.OWNER)

    response1 = await create_client(client, "Alpha Clinic")
    assert response1.status_code == 201
    response2 = await create_client(client, "Beta Clinic")
    assert response2.status_code == 201

    response_get = await client.get("/api/v1/crm/clients?search=alpha")
    assert response_get.status_code == 200
    response_get_data = response_get.json()
    assert len(response_get_data) == 1
    assert response_get_data[0]["organization_name"] == "Alpha Clinic"


@pytest.mark.parametrize(
    "role",
    [
        UserRole.STOREKEEPER,
        UserRole.CHIEF_ACCOUNTANT,
    ],
)
async def test_get_clients_forbidden(client, set_role, role):
    set_role(role)

    # Проверяем получение списка
    response = await client.get("/api/v1/crm/clients")
    assert response.status_code == 403

    # Проверяем получение отдельного клиента
    response = await client.get("/api/v1/crm/clients/1")
    assert response.status_code == 403


async def test_only_owner_can_delete_client(client, set_role):
    set_role(UserRole.OWNER)
    response_create = await create_client(client)
    assert response_create.status_code == 201
    response_create_data = response_create.json()

    set_role(UserRole.OFFICE_MANAGER)
    response_delete = await client.delete(f"/api/v1/crm/clients/{response_create_data['id']}")
    assert response_delete.status_code == 403

    set_role(UserRole.OWNER)
    response_delete = await client.delete(f"/api/v1/crm/clients/{response_create_data['id']}")
    assert response_delete.status_code == 204
    response_get = await client.get(f"/api/v1/crm/clients/{0}")
    assert response_get.status_code == 404
