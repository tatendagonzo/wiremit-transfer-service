"""Request and response schemas for the transfer API."""

from datetime import datetime
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class TransferStatus(str, Enum):
    """Permitted transfer statuses."""

    PENDING = "PENDING"
    PAID = "PAID"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class TransferCreate(BaseModel):
    """Validate incoming transfer requests."""

    model_config = ConfigDict(extra="forbid")

    customerId: int = Field(
        gt=0,
        strict=True,
        le=2147483647,
    )

    recipientId: int = Field(
        gt=0,
        strict=True,
        le=2147483647,
    )

    amount: Decimal = Field(
        ge=Decimal("10.00"),
        le=Decimal("1000.00"),
        decimal_places=2,
        allow_inf_nan=False,
    )


class TransferResponse(BaseModel):
    """Represent a saved transfer."""

    id: int
    customer_id: int
    recipient_id: int
    amount: Decimal
    fee: Decimal
    total: Decimal
    status: TransferStatus
    created_at: datetime


class CustomerResponse(BaseModel):
    """Customer details for the web interface."""

    id: int
    full_name: str


class RecipientResponse(BaseModel):
    """Saved recipient details."""

    id: int
    customer_id: int
    full_name: str
    country: str