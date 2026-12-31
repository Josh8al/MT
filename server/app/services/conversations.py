import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Conversation, Handoff, Message


async def create_conversation(
    session: AsyncSession, customer_id: uuid.UUID
) -> Conversation:
    conversation = Conversation(customer_id=customer_id)
    session.add(conversation)
    await session.commit()
    await session.refresh(conversation)
    return conversation


async def get_conversation(
    session: AsyncSession, conversation_id: uuid.UUID
) -> Conversation | None:
    return await session.get(Conversation, conversation_id)


async def list_messages(
    session: AsyncSession, conversation_id: uuid.UUID
) -> list[Message]:
    result = await session.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)
    )
    return list(result.scalars())


async def add_message(
    session: AsyncSession, conversation_id: uuid.UUID, role: str, content: str
) -> Message:
    message = Message(conversation_id=conversation_id, role=role, content=content)
    session.add(message)
    await session.commit()
    await session.refresh(message)
    return message


async def create_handoff(
    session: AsyncSession, conversation: Conversation, reason: str
) -> Handoff:
    locked = (
        await session.execute(
            select(Conversation)
            .where(Conversation.id == conversation.id)
            .with_for_update()
        )
    ).scalar_one()

    existing = (
        await session.execute(
            select(Handoff)
            .where(
                Handoff.conversation_id == locked.id,
                Handoff.status.in_(("open", "assigned")),
            )
            .order_by(Handoff.created_at.desc())
        )
    ).scalars().first()

    if existing is not None:
        locked.status = "handed_off"
        await session.commit()
        await session.refresh(existing)
        return existing

    handoff = Handoff(
        conversation_id=locked.id,
        reason=reason,
        status="open",
    )
    locked.status = "handed_off"
    session.add(handoff)
    await session.commit()
    await session.refresh(handoff)
    return handoff


async def list_handoffs(
    session: AsyncSession, status: str | None = None
) -> list[Handoff]:
    query = select(Handoff)
    if status:
        query = query.where(Handoff.status == status)
    result = await session.execute(query.order_by(Handoff.created_at))
    return list(result.scalars())


async def update_handoff(
    session: AsyncSession,
    handoff_id: uuid.UUID,
    status: str | None,
    assigned_to: str | None,
) -> Handoff | None:
    handoff = await session.get(Handoff, handoff_id)
    if handoff is None:
        return None
    if status is not None:
        handoff.status = status
    if assigned_to is not None:
        handoff.assigned_to = assigned_to
    await session.commit()
    await session.refresh(handoff)
    return handoff