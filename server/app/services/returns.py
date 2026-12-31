import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import OrderItem, ReturnRequest

RETURN_WINDOW_DAYS = 30

@dataclass
class Eligibility:
    eligible: bool
    reason: str  
    days_left: int | None = None  
    refund_amount: Decimal | None = None


async def _load_item(
    session: AsyncSession, customer_id: uuid.UUID, order_item_id: uuid.UUID
) -> OrderItem | None:
    query = (
        select(OrderItem)
        .where(OrderItem.id == order_item_id)
        .options(
            selectinload(OrderItem.order),
            selectinload(OrderItem.product),
            selectinload(OrderItem.returns),
        )
    )
    item = (await session.execute(query)).scalar_one_or_none()
    if item is None or item.order.customer_id != customer_id:
        return None
    return item


def evaluate(item: OrderItem, quantity: int, now: datetime) -> Eligibility:
    order = item.order
    if order.status != "delivered" or order.delivered_at is None:
        return Eligibility(False, "not_delivered")
    if not item.product.returnable:
        return Eligibility(False, "final_sale")
    delivered_at = order.delivered_at
    if delivered_at.tzinfo is None:
        delivered_at = delivered_at.replace(tzinfo=timezone.utc)
    days_left = RETURN_WINDOW_DAYS - (now - delivered_at).days
    if days_left < 0:
        return Eligibility(False, "window_expired", days_left)
    already = sum(r.quantity for r in item.returns if r.status != "rejected")
    if quantity > item.quantity - already:
        return Eligibility(False, "already_returned", days_left)
    return Eligibility(True, "ok", days_left, item.unit_price * quantity)


async def check_return_eligibility(
    session: AsyncSession,
    customer_id: uuid.UUID,
    order_item_id: uuid.UUID,
    quantity: int = 1,
) -> Eligibility | None:
    item = await _load_item(session, customer_id, order_item_id)
    if item is None:
        return None
    return evaluate(item, quantity, datetime.now(timezone.utc))


async def create_return(
    session: AsyncSession,
    customer_id: uuid.UUID,
    order_item_id: uuid.UUID,
    quantity: int,
    reason: str,
) -> ReturnRequest | None:
    item = await _load_item(session, customer_id, order_item_id)
    if item is None:
        return None
    result = evaluate(item, quantity, datetime.now(timezone.utc))
    if not result.eligible:
        raise ValueError(result.reason)
    request = ReturnRequest(
        order_item_id=item.id,
        quantity=quantity,
        reason=reason,
        refund_amount=result.refund_amount,
    )
    session.add(request)
    await session.commit()
    return request