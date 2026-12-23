from pydantic import BaseModel, ConfigDict, Field


class CompanyBase(BaseModel):
    organization_name: str = Field(min_length=1, max_length=100)
    director_name: str | None = Field(
        default=None,
        max_length=100,
    )
    chief_accountant_name: str | None = Field(
        default=None,
        max_length=100,
    )
    address: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=30)
    tax_id: str | None = Field(default=None, max_length=34)
    bank_account: str | None = Field(default=None, max_length=34)
    bank_mfo: str | None = Field(default=None, max_length=34)
    bank_name: str | None = Field(default=None, max_length=255)
    vat_registration_code: str | None = Field(default=None, max_length=50)

    model_config = ConfigDict(str_strip_whitespace=True)


class CompanyUpdate(CompanyBase):
    pass


class CompanyResponse(CompanyBase):
    id: int

    model_config = ConfigDict(
        from_attributes=True,
        str_strip_whitespace=True,
    )
