from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import PolicyChunk
from app.services.embeddings import embed


async def search_policy(session: AsyncSession, query: str, k: int = 3) -> list[dict]:
    [vector] = await embed([query])
    distance = PolicyChunk.embedding.cosine_distance(vector)
    rows = await session.execute(
        select(PolicyChunk.section, PolicyChunk.content, distance.label("distance"))
        .order_by(distance)
        .limit(k)
    )
    return [
        {"section": section, "content": content, "distance": float(dist)}
        for section, content, dist in rows
    ]