from decimal import Decimal

import pytest

from app.models.user_role import UserRole
from app.models.warehouse import OperationType


@pytest.fixture
async def material(client, set_role):
    set_role(UserRole.OWNER)

    data = {
        "name": "sugar",
        "unit": "L",
        "min_stock": "0",
        "one_price": "0",
    }

    response = await client.post(
        "/api/v1/warehouse/raw-materials",
        json=data,
    )

    assert response.status_code == 201

    create_data = response.json()

    return {
        "id": create_data["id"],
        "name": create_data["name"],
    }


async def post_operation(client, kind, raw_material_id, quantity, comment=None):
    data = {
        "raw_material_id": raw_material_id,
        "quantity": quantity,
        "comment": comment,
    }

    return await client.post(
        f"/api/v1/warehouse/operations/{kind}",
        json=data,
    )


async def get_current_stock(client, name):
    response = await client.get(f"/api/v1/warehouse/raw-materials/{name}")

    assert response.status_code == 200

    return Decimal(response.json()["current_stock"])


async def test_income_operation(client, material, set_role, seed_user):
    set_role(UserRole.STOREKEEPER)

    response_income = await post_operation(client, "income", material["id"], "10.5")

    assert response_income.status_code == 201

    income_data = response_income.json()

    assert income_data["operation_type"] == OperationType.PRIHOD
    assert Decimal(income_data["quantity"]) == Decimal("10.5")

    assert await get_current_stock(client, material["name"]) == Decimal("10.5")


async def test_expense_operation(client, material, set_role, seed_user):
    set_role(UserRole.STOREKEEPER)

    response_income = await post_operation(client, "income", material["id"], "10.5")

    assert response_income.status_code == 201

    response_expense = await post_operation(client, "expense", material["id"], "3")

    assert response_expense.status_code == 201

    expense_data = response_expense.json()

    assert expense_data["operation_type"] == OperationType.RASHOD
    assert Decimal(expense_data["quantity"]) == 3

    assert await get_current_stock(client, material["name"]) == Decimal("7.5")


async def test_expense_more_than_stock_returns_409(client, material, set_role, seed_user):
    set_role(UserRole.STOREKEEPER)

    response_income = await post_operation(client, "income", material["id"], "5")

    assert response_income.status_code == 201

    response_expense = await post_operation(client, "expense", material["id"], "100")

    assert response_expense.status_code == 409

    assert await get_current_stock(client, material["name"]) == 5

    response_journal = await client.get("/api/v1/warehouse/operations")

    assert response_journal.status_code == 200

    journal_data = response_journal.json()

    assert len(journal_data) == 1
    assert journal_data[0]["operation_type"] == OperationType.PRIHOD


async def test_return_operation(client, material, set_role, seed_user):
    set_role(UserRole.STOREKEEPER)

    response_income = await post_operation(client, "income", material["id"], "10")

    assert response_income.status_code == 201

    response_expense = await post_operation(client, "expense", material["id"], "3")

    assert response_expense.status_code == 201

    response_return = await post_operation(client, "return", material["id"], "2")

    assert response_return.status_code == 201

    return_data = response_return.json()

    assert return_data["operation_type"] == OperationType.VOZVRAT
    assert Decimal(return_data["quantity"]) == 2

    assert await get_current_stock(client, material["name"]) == 9


@pytest.mark.parametrize("kind", ["income", "expense", "return"])
@pytest.mark.parametrize("quantity", ["0", "-5", "1.2345"])
async def test_invalid_operation_quantity(
    client,
    set_role,
    seed_user,
    kind,
    quantity,
):
    set_role(UserRole.STOREKEEPER)

    response = await post_operation(
        client,
        kind,
        1,
        quantity,
    )

    assert response.status_code == 422


@pytest.mark.parametrize("kind", ["income", "expense", "return"])
async def test_operation_material_not_found(
    client,
    set_role,
    seed_user,
    kind,
):
    set_role(UserRole.STOREKEEPER)

    response = await post_operation(
        client,
        kind,
        9999,
        "1",
    )

    assert response.status_code == 404


@pytest.mark.parametrize("kind", ["income", "expense", "return"])
async def test_owner_cannot_perform_operations(client, set_role, seed_user, kind):
    set_role(UserRole.OWNER)

    response = await post_operation(
        client,
        kind,
        1,
        "1",
    )

    assert response.status_code == 403
