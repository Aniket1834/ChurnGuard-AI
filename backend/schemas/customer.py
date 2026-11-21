
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CustomerCreate(BaseModel):

    # Customer Information
    customer_id: str = Field(
        ...,
        min_length=1,
        max_length=50
    )

    gender: str | None = None
    senior_citizen: bool = False
    partner: bool = False
    dependents: bool = False

    # Subscription Information
    tenure: int = Field(
        default=0,
        ge=0
    )

    phone_service: bool | None = None
    multiple_lines: str | None = None

    internet_service: str | None = None
    online_security: str | None = None
    online_backup: str | None = None
    device_protection: str | None = None
    tech_support: str | None = None
    streaming_tv: str | None = None
    streaming_movies: str | None = None

    # Contract and Billing Information
    contract: str | None = None
    paperless_billing: bool | None = None
    payment_method: str | None = None

    monthly_charges: Decimal | None = Field(
        default=None,
        ge=0
    )

    total_charges: Decimal | None = Field(
        default=None,
        ge=0
    )


class CustomerResponse(BaseModel):

    id: int
    customer_id: str

    gender: str | None
    senior_citizen: bool
    partner: bool
    dependents: bool

    tenure: int
    phone_service: bool | None
    multiple_lines: str | None

    internet_service: str | None
    online_security: str | None
    online_backup: str | None
    device_protection: str | None
    tech_support: str | None
    streaming_tv: str | None
    streaming_movies: str | None

    contract: str | None
    paperless_billing: bool | None
    payment_method: str | None

    monthly_charges: Decimal | None
    total_charges: Decimal | None

    is_active: bool

    model_config = ConfigDict(from_attributes=True)
