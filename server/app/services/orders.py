import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Order, OrderItem

CANCELLABLE = {"placed", "processing"}


async def list_orders(
    session: AsyncSession, customer_id: uuid.UUID, status: str | None = None
) -> list[Order]:
    query = select(Order).where(Order.customer_id == customer_id)
    if status:
        query = query.where(Order.status == status)
    result = await session.execute(query.order_by(Order.placed_at.desc()))
    return list(result.scalars())


async def get_order(session: AsyncSession, order_id: uuid.UUID) -> Order | None:
    query = (
        select(Order)
        .where(Order.id == order_id)
        .options(selectinload(Order.items).selectinload(OrderItem.product))
    )
    result = await session.execute(query)
    return result.scalar_one_or_none()


async def cancel_order(session: AsyncSession, order_id: uuid.UUID) -> Order | None:
    order = await get_order(session, order_id)
    if order is None:
        return None
    if order.status not in CANCELLABLE:
        raise ValueError(f"An order with status '{order.status}' cannot be cancelled")
    order.status = "cancelled"
    await session.commit()
    return order