from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Client(Base):
    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_name: Mapped[str] = mapped_column(sa.String(100), nullable=False, unique=True)
    director_name: Mapped[str | None] = mapped_column(sa.String(100), nullable=True)
    address: Mapped[str | None] = mapped_column(sa.String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(sa.String(30), nullable=True)
    agreements: Mapped[str | None] = mapped_column(sa.Text, nullable=True)
    comment: Mapped[str | None] = mapped_column(sa.Text, nullable=True)
    # ИНН
    tax_id: Mapped[str | None] = mapped_column(sa.String(34), nullable=True)
    # Расчетный счет
    bank_account: Mapped[str | None] = mapped_column(sa.String(34), nullable=True)
    # МФО
    bank_mfo: Mapped[str | None] = mapped_column(sa.String(34), nullable=True)
    bank_name: Mapped[str | None] = mapped_column(sa.String(255), nullable=True)
    # Регистрационный код плательщика НДС
    vat_registration_code: Mapped[str | None] = mapped_column(sa.String(50), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=sa.func.now(),
    )


class ClientNote(Base):
    __tablename__ = "client_notes"
    id: Mapped[int] = mapped_column(primary_key=True)
    client_id: Mapped[int] = mapped_column(
        sa.ForeignKey("clients.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    text: Mapped[str] = mapped_column(
        sa.Text,
        nullable=False,
    )
    user_id: Mapped[int] = mapped_column(
        sa.ForeignKey("users.id"),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=sa.func.now(),
    )
