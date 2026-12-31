import asyncio
import re
from pathlib import Path

from sqlalchemy import delete

from app.db.models import PolicyChunk
from app.db.session import SessionLocal, engine
from app.services.embeddings import embed

POLICY_PATH = Path(__file__).parent / "data" / "return_policy.md"


def split_sections(text: str) -> list[tuple[str, str]]:
    parts = re.split(r"^## ", text, flags=re.MULTILINE)[1:]
    sections = []
    for part in parts:
        title, _, body = part.partition("\n")
        sections.append((title.strip(), body.strip()))
    return sections


async def ingest() -> None:
    sections = split_sections(POLICY_PATH.read_text(encoding="utf-8"))
    texts = [f"{title}\n{body}" for title, body in sections]
    vectors = await embed(texts)

    async with SessionLocal() as session:
        await session.execute(delete(PolicyChunk))
        session.add_all(
            PolicyChunk(section=title, content=text, embedding=vector)
            for (title, _), text, vector in zip(sections, texts, vectors)
        )
        await session.commit()
    print(f"Stored {len(sections)} policy sections.")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(ingest())