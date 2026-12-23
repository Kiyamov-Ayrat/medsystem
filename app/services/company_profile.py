from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.company_profile import CompanyProfile
from app.schemas.company_profile import CompanyUpdate


async def get_company_profile(db: AsyncSession) -> CompanyProfile:
    profile = await db.get(CompanyProfile, 1)

    if profile is None:
        raise NotFoundError("Company profile is not set")

    return profile


async def save_company_profile(data: CompanyUpdate, db: AsyncSession) -> CompanyProfile:
    profile = await db.get(CompanyProfile, 1)

    if profile is None:
        profile = CompanyProfile(
            id=1,
            **data.model_dump(),
        )
        db.add(profile)
    else:
        for field, value in data.model_dump().items():
            setattr(profile, field, value)

    await db.commit()

    return profile
