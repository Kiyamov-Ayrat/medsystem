import pytest

from app.models.user_role import UserRole
from tests.helpers import create_client


async def post_note(client, client_id, text="note"):
    return await client.post(
        f"/api/v1/crm/clients/{client_id}/notes",
        json={"text": text},
    )


async def test_create_client_note(client, set_role, seed_user):
    set_role(UserRole.OFFICE_MANAGER)

    response_client = await create_client(client)
    assert response_client.status_code == 201

    client_id = response_client.json()["id"]

    response_note = await post_note(client, client_id, "Test note")

    assert response_note.status_code == 201

    note = response_note.json()

    assert note["id"] is not None
    assert note["client_id"] == client_id
    assert note["text"] == "Test note"
    assert note["user_id"] == 1
    assert note["created_at"] is not None


async def test_get_client_notes_order(client, set_role, seed_user):
    set_role(UserRole.OFFICE_MANAGER)

    response_client = await create_client(client)
    assert response_client.status_code == 201

    client_id = response_client.json()["id"]

    response1 = await post_note(client, client_id, "first")
    response2 = await post_note(client, client_id, "second")

    assert response1.status_code == 201
    assert response2.status_code == 201

    response = await client.get(f"/api/v1/crm/clients/{client_id}/notes")

    assert response.status_code == 200

    notes = response.json()

    assert len(notes) == 2
    assert notes[0]["text"] == "second"
    assert notes[1]["text"] == "first"


async def test_notes_client_not_found(client, set_role, seed_user):
    set_role(UserRole.OFFICE_MANAGER)

    response_post = await post_note(client, 9999)
    assert response_post.status_code == 404

    response_get = await client.get("/api/v1/crm/clients/9999/notes")
    assert response_get.status_code == 404


@pytest.mark.parametrize(
    "role",
    [
        UserRole.STOREKEEPER,
        UserRole.CHIEF_ACCOUNTANT,
    ],
)
async def test_client_notes_forbidden(client, set_role, seed_user, role):
    set_role(role)

    response_post = await post_note(client, 9999)
    assert response_post.status_code == 403

    response_get = await client.get("/api/v1/crm/clients/9999/notes")
    assert response_get.status_code == 403


@pytest.mark.parametrize("text", ["", "   "])
async def test_client_note_empty_text(client, set_role, seed_user, text):
    set_role(UserRole.OFFICE_MANAGER)

    response_client = await create_client(client)
    assert response_client.status_code == 201

    client_id = response_client.json()["id"]

    response = await post_note(client, client_id, text)

    assert response.status_code == 422
