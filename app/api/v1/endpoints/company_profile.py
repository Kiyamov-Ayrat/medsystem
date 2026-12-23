from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_role
from app.db.session import get_db
from app.models import UserRole
from app.models.user import User
from app.schemas.company_profile import CompanyResponse, CompanyUpdate
from app.services.company_profile import get_company_profile, save_company_profile

router = APIRouter()


@router.get(
    "",
    response_model=CompanyResponse,
)
async def profile_get(
    current_user: Annotated[
        User,
        Depends(require_role(UserRole.OWNER, UserRole.OFFICE_MANAGER)),
    ],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    return await get_company_profile(db)


@router.put(
    "",
    response_model=CompanyResponse,
)
async def profile_put(
    data: CompanyUpdate,
    current_user: Annotated[
        User,
        Depends(require_role(UserRole.OWNER, UserRole.OFFICE_MANAGER)),
    ],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    return await save_company_profile(data, db)
