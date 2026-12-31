import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.dependencies import get_current_customer_id
from app.schemas import ReturnCreate, ReturnEligibilityOut, ReturnOut
from app.services import returns as svc

router = APIRouter(tags=["returns"])


@router.get(
    "/order-items/{order_item_id}/return-eligibility",
    response_model=ReturnEligibilityOut,
)
async def return_eligibility(
    order_item_id: uuid.UUID,
    quantity: int = Query(default=1, ge=1),
    customer_id: uuid.UUID = Depends(get_current_customer_id),
    session: AsyncSession = Depends(get_session),
):
    result = await svc.check_return_eligibility(
        session, customer_id, order_item_id, quantity
    )
    if result is None:
        raise HTTPException(404, "Order item not found")
    return result


@router.post(
    "/order-items/{order_item_id}/returns",
    response_model=ReturnOut,
    status_code=201,
)
async def create_return(
    order_item_id: uuid.UUID,
    body: ReturnCreate,
    customer_id: uuid.UUID = Depends(get_current_customer_id),
    session: AsyncSession = Depends(get_session),
):
    try:
        request = await svc.create_return(
            session, customer_id, order_item_id, body.quantity, body.reason
        )
    except ValueError as e:
        raise HTTPException(409, str(e))
    if request is None:
        raise HTTPException(404, "Order item not found")
    return request