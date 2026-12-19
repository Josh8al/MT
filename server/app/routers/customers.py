import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas import CustomerOut
from app.services import customers as svc

router = APIRouter(prefix="/customers", tags=["customers"])


@router.get("", response_model=CustomerOut)
async def find_customer(email: str, session: AsyncSession = Depends(get_session)):
    customer = await svc.get_customer_by_email(session, email)
    if customer is None:
        raise HTTPException(404, "Customer not found")
    return customer


@router.get("/{customer_id}", response_model=CustomerOut)
async def get_customer(
    customer_id: uuid.UUID, session: AsyncSession = Depends(get_session)
):
    customer = await svc.get_customer(session, customer_id)
    if customer is None:
        raise HTTPException(404, "Customer not found")
    return customer