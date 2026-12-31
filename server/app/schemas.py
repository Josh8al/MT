import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class CustomerOut(ORM):
    customer_id: uuid.UUID = Field(validation_alias="id")
    email: str
    full_name: str
    preferred_language: str
    created_at: datetime


class ProductOut(ORM):
    product_id: uuid.UUID = Field(validation_alias="id")
    sku: str
    name: str
    description: str | None
    price: Decimal
    stock: int
    attributes: dict


class OrderOut(ORM):
    order_id: uuid.UUID = Field(validation_alias="id")
    customer_id: uuid.UUID
    status: str
    total: Decimal
    tracking_number: str | None
    placed_at: datetime


class OrderItemOut(ORM):
    order_item_id: uuid.UUID = Field(validation_alias="id")
    quantity: int
    unit_price: Decimal
    product: ProductOut


class OrderDetailOut(OrderOut):
    items: list[OrderItemOut]


class TrackingOut(ORM):
    order_id: uuid.UUID
    status: str
    tracking_number: str | None


class ConversationCreate(BaseModel):
    customer_id: uuid.UUID


class ConversationOut(ORM):
    conversation_id: uuid.UUID = Field(validation_alias="id")
    customer_id: uuid.UUID
    status: str
    created_at: datetime


class MessageCreate(BaseModel):
    content: str


class MessageOut(ORM):
    message_id: uuid.UUID = Field(validation_alias="id")
    role: str
    content: str
    created_at: datetime


class HandoffCreate(BaseModel):
    reason: str


class HandoffUpdate(BaseModel):
    status: str | None = None
    assigned_to: str | None = None


class HandoffOut(ORM):
    handoff_id: uuid.UUID = Field(validation_alias="id")
    conversation_id: uuid.UUID
    status: str
    reason: str
    assigned_to: str | None
    created_at: datetime

class ReturnEligibilityOut(BaseModel):
    eligible: bool
    reason: str
    days_left: int | None = None
    refund_amount: Decimal | None = None


class ReturnCreate(BaseModel):
    quantity: int = Field(default=1, ge=1)
    reason: str = Field(min_length=3)


class ReturnOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    order_item_id: uuid.UUID
    quantity: int
    reason: str
    status: str
    refund_amount: Decimal
    created_at: datetime