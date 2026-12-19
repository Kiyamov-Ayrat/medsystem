from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_role
from app.db.session import get_db
from app.models import UserRole
from app.models.user import User
from app.schemas.client import (
    ClientCreate,
    ClientResponse,
    ClientUpdate,
)
from app.services.client_service import (
    create_client,
    delete_client,
    get_client,
    list_clients,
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
