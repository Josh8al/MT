from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.services import policy as svc

router = APIRouter(tags=["policy"])


@router.get("/policy/search")
async def policy_search(
    q: str = Query(min_length=3),
    k: int = Query(default=3, ge=1, le=10),
    session: AsyncSession = Depends(get_session),
):
    return await svc.search_policy(session, q, k)