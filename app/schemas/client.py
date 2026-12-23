from datetime import datetime

from pydantic import BaseModel, Field


class ClientBase(BaseModel):
    organization_name: str = Field(min_length=1, max_length=100)
    director_name: str | None = Field(
        default=None,
        max_length=100,
    )
    address: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=30)
    agreements: str | None = None
    comment: str | None = None
    tax_id: str | None = Field(default=None, max_length=34)
    bank_account: str | None = Field(default=None, max_length=34)
    bank_mfo: str | None = Field(default=None, max_length=34)
    bank_name: str | None = Field(default=None, max_length=255)
    vat_registration_code: str | None = Field(default=None, max_length=50)


class ClientCreate(ClientBase):
    pass


class ClientUpdate(BaseModel):
    organization_name: str | None = Field(default=None, min_length=1, max_length=100)
    director_name: str | None = Field(default=None, max_length=100)
    address: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=30)
    agreements: str | None = None
    comment: str | None = None
    tax_id: str | None = Field(default=None, max_length=34)
    bank_account: str | None = Field(default=None, max_length=34)
    bank_mfo: str | None = Field(default=None, max_length=34)
    bank_name: str | None = Field(default=None, max_length=255)
    vat_registration_code: str | None = Field(default=None, max_length=50)


class ClientResponse(ClientBase):
    id: int
    created_at: datetime
    model_config = {"from_attributes": True}


class ClientNoteBase(BaseModel):
    text: str = Field(min_length=1)

    model_config = {"str_strip_whitespace": True}


class ClientNoteCreate(ClientNoteBase):
    pass


class ClientNoteResponse(BaseModel):
    id: int
    client_id: int
    text: str
    user_id: int
    created_at: datetime

    model_config = {"from_attributes": True}
