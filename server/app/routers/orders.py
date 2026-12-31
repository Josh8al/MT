import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.dependencies import get_current_customer_id
from app.schemas import OrderDetailOut, OrderOut, TrackingOut
from app.services import customers as customer_svc
from app.services import orders as svc

router = APIRouter(tags=["orders"])


@router.get("/customers/{customer_id}/orders", response_model=list[OrderOut])
async def customer_orders(
    customer_id: uuid.UUID,
    status: str | None = None,
    session: AsyncSession = Depends(get_session),
):
    if await customer_svc.get_customer(session, customer_id) is None:
        raise HTTPException(404, "Customer not found")
    return await svc.list_orders(session, customer_id, status)


@router.get("/orders/{order_id}", response_model=OrderDetailOut)
async def get_order(order_id: uuid.UUID, session: AsyncSession = Depends(get_session), customer_id: uuid.UUID = Depends(get_current_customer_id)):
    order = await svc.get_order(session, order_id, customer_id)
    if order is None:
        raise HTTPException(404, "Order not found")
    return order


@router.get("/orders/{order_id}/tracking", response_model=TrackingOut)
async def get_tracking(
    order_id: uuid.UUID, session: AsyncSession = Depends(get_session), customer_id: uuid.UUID = Depends(get_current_customer_id)
):
    order = await svc.get_order(session, order_id, customer_id)
    if order is None:
        raise HTTPException(404, "Order not found")
    return TrackingOut(
        order_id=order.id, status=order.status, tracking_number=order.tracking_number
    )



@router.post("/orders/{order_id}/cancel", response_model=OrderOut)
async def cancel_order(
    order_id: uuid.UUID, session: AsyncSession = Depends(get_session), customer_id: uuid.UUID = Depends(get_current_customer_id)
):
    try:
        order = await svc.cancel_order(session, order_id, customer_id)
    except ValueError as e:
        raise HTTPException(409, str(e))
    if order is None:
        raise HTTPException(404, "Order not found")
    return order