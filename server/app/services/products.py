import uuid

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Product


async def get_product(session: AsyncSession, product_id: uuid.UUID) -> Product | None:
    return await session.get(Product, product_id)


async def search_products(
    session: AsyncSession,
    q: str | None = None,
    sku: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> list[Product]:
    query = select(Product)
    if sku:
        query = query.where(Product.sku == sku)
    if q:
        pattern = f"%{q}%"
        query = query.where(
            or_(Product.name.ilike(pattern), Product.description.ilike(pattern))
        )
    result = await session.execute(
        query.order_by(Product.name).limit(limit).offset(offset)
    )
    return list(result.scalars())