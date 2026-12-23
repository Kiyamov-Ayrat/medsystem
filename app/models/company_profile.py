import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class CompanyProfile(Base):
    __tablename__ = "company_profile"

    __table_args__ = (
        sa.CheckConstraint(
            "id = 1",
            name="ck_company_profile_single_row",
        ),
    )

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=False)
    organization_name: Mapped[str] = mapped_column(sa.String(100), nullable=False)
    director_name: Mapped[str | None] = mapped_column(sa.String(100), nullable=True)
    chief_accountant_name: Mapped[str | None] = mapped_column(sa.String(100), nullable=True)
    address: Mapped[str | None] = mapped_column(sa.String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(sa.String(30), nullable=True)
    # ИНН
    tax_id: Mapped[str | None] = mapped_column(sa.String(34), nullable=True)
    # Расчетный счет
    bank_account: Mapped[str | None] = mapped_column(sa.String(34), nullable=True)
    # МФО
    bank_mfo: Mapped[str | None] = mapped_column(sa.String(34), nullable=True)
    bank_name: Mapped[str | None] = mapped_column(sa.String(255), nullable=True)
    # Регистрационный код плательщика НДС
    vat_registration_code: Mapped[str | None] = mapped_column(sa.String(50), nullable=True)
