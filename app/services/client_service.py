from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.models.client import Client, ClientNote
from app.models.user import User
from app.schemas.client import ClientCreate, ClientNoteCreate, ClientUpdate


async def create_client(data: ClientCreate, db: AsyncSession) -> Client:
    client = Client(**data.model_dump())

    db.add(client)

    try:
        await db.flush()
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise ConflictError(f"Organization {data.organization_name} already exists") from exc

    return client


async def get_client(client_id: int, db: AsyncSession) -> Client:
    client = await db.get(Client, client_id)

    if client is None:
        raise NotFoundError(f"Client {client_id} not found")

    return client


async def list_clients(
    db: AsyncSession,
    search: str | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list[Client]:
    query = select(Client)

    if search:
        search_pattern = f"%{search}%"
        query = query.where(
            or_(
                Client.organization_name.ilike(search_pattern),
                Client.director_name.ilike(search_pattern),
                Client.address.ilike(search_pattern),
            )
        )

    query = query.order_by(Client.organization_name).limit(limit).offset(offset)

    result = await db.execute(query)

    return list(result.scalars().all())


async def update_client(
    client_id: int,
    data: ClientUpdate,
    db: AsyncSession,
) -> Client:
    client = await get_client(client_id=client_id, db=db)

    update_data = data.model_dump(exclude_unset=True)

    # Сохраняем название до изменения объекта и возможного rollback.
    organization_name = update_data.get("organization_name") or client.organization_name

    for field, value in update_data.items():
        if field == "organization_name" and value is None:
            continue

        setattr(client, field, value)

    try:
        await db.flush()
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise ConflictError(f"Organization {organization_name} already exists") from exc

    return client


async def delete_client(client_id: int, db: AsyncSession) -> None:
    client = await get_client(
        client_id=client_id,
        db=db,
    )

    await db.delete(client)
    await db.flush()
    await db.commit()


async def create_note(client_id: int, data: ClientNoteCreate, db: AsyncSession, user: User) -> ClientNote:
    client = await get_client(client_id, db)

    client_note = ClientNote(
        client_id=client.id,
        text=data.text,
        user_id=user.id,
    )
    db.add(client_note)
    await db.commit()
    await db.refresh(client_note)

    return client_note


async def list_notes(
    client_id: int,
    db: AsyncSession,
    limit: int = 50,
    offset: int = 0,
) -> list[ClientNote]:
    client = await get_client(client_id, db)

    query = (
        select(ClientNote)
        .where(ClientNote.client_id == client.id)
        .order_by(ClientNote.created_at.desc(), ClientNote.id.desc())
        .limit(limit)
        .offset(offset)
    )
    result = await db.execute(query)

    return list(result.scalars().all())
