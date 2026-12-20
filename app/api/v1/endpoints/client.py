from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_role
from app.db.session import get_db
from app.models import UserRole
from app.models.user import User
from app.schemas.client import (
    ClientCreate,
    ClientNoteCreate,
    ClientNoteResponse,
    ClientResponse,
    ClientUpdate,
)
from app.services.client_service import (
    create_client,
    create_note,
    delete_client,
    get_client,
    list_clients,
    list_notes,
    update_client,
)

router = APIRouter()


@router.post(
    "/clients",
    response_model=ClientResponse,
    status_code=201,
)
async def client_create(
    data: ClientCreate,
    current_user: Annotated[User, Depends(require_role(UserRole.OWNER, UserRole.OFFICE_MANAGER))],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    return await create_client(data, db)


@router.get(
    "/clients/{client_id}",
    response_model=ClientResponse,
)
async def client_get(
    client_id: int,
    current_user: Annotated[User, Depends(require_role(UserRole.OWNER, UserRole.OFFICE_MANAGER))],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    return await get_client(client_id, db)


@router.get(
    "/clients",
    response_model=list[ClientResponse],
)
async def client_list(
    current_user: Annotated[User, Depends(require_role(UserRole.OWNER, UserRole.OFFICE_MANAGER))],
    db: Annotated[AsyncSession, Depends(get_db)],
    search: str | None = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    return await list_clients(db, search, limit, offset)


@router.patch(
    "/clients/{client_id}",
    response_model=ClientResponse,
)
async def client_update(
    client_id: int,
    data: ClientUpdate,
    current_user: Annotated[User, Depends(require_role(UserRole.OWNER, UserRole.OFFICE_MANAGER))],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    return await update_client(client_id, data, db)


@router.delete(
    "/clients/{client_id}",
    status_code=204,
)
async def client_delete(
    client_id: int,
    current_user: Annotated[User, Depends(require_role(UserRole.OWNER))],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    await delete_client(client_id, db)


@router.post(
    "/clients/{client_id}/notes",
    status_code=201,
    response_model=ClientNoteResponse,
)
async def client_note_create(
    client_id: int,
    data: ClientNoteCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role(UserRole.OWNER, UserRole.OFFICE_MANAGER))],
):
    return await create_note(client_id, data, db, current_user)


@router.get(
    "/clients/{client_id}/notes",
    response_model=list[ClientNoteResponse],
)
async def client_note_list(
    current_user: Annotated[User, Depends(require_role(UserRole.OWNER, UserRole.OFFICE_MANAGER))],
    client_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    return await list_notes(client_id, db, limit, offset)
