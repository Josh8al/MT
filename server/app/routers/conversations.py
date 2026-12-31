import uuid
import logging

from app.agents.graph import run_agent

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas import (
    ConversationCreate,
    ConversationOut,
    HandoffCreate,
    HandoffOut,
    MessageCreate,
    MessageOut,
)
from app.services import conversations as svc
from app.services import customers as customer_svc

router = APIRouter(prefix="/conversations", tags=["conversations"])
logger = logging.getLogger(__name__)

async def _get_or_404(session: AsyncSession, conversation_id: uuid.UUID):
    conversation = await svc.get_conversation(session, conversation_id)
    if conversation is None:
        raise HTTPException(404, "Conversation not found")
    return conversation


@router.post("", response_model=ConversationOut, status_code=201)
async def start_conversation(
    body: ConversationCreate, session: AsyncSession = Depends(get_session)
):
    if await customer_svc.get_customer(session, body.customer_id) is None:
        raise HTTPException(404, "Customer not found")
    return await svc.create_conversation(session, body.customer_id)


@router.get("/{conversation_id}/messages", response_model=list[MessageOut])
async def get_messages(
    conversation_id: uuid.UUID, session: AsyncSession = Depends(get_session)
):
    await _get_or_404(session, conversation_id)
    return await svc.list_messages(session, conversation_id)


@router.post("/{conversation_id}/messages", response_model=MessageOut, status_code=201)
async def send_message(
    conversation_id: uuid.UUID,
    body: MessageCreate,
    session: AsyncSession = Depends(get_session),
):
    conversation = await _get_or_404(session, conversation_id)
    user_msg = await svc.add_message(session, conversation_id, "user", body.content)
    
    if conversation.status == "handed_off":
        return user_msg
    
    history = await svc.list_messages(session, conversation_id)
    customer = await customer_svc.get_customer(session, conversation.customer_id)
    try:
        reply = await run_agent(session, conversation, customer, history)
    except Exception:
        logger.exception("Agent failed for conversation %s", conversation_id)
        reply = (
            "I'm having trouble processing that right now. "
            "I've flagged this conversation for a human agent to follow up."
        )
        await svc.create_handoff(session, conversation, "Agent error during reply")    await svc.add_message(session, conversation_id, "assistant", reply)
    return user_msg

@router.post("/{conversation_id}/handoff", response_model=HandoffOut, status_code=201)
async def request_handoff(
    conversation_id: uuid.UUID,
    body: HandoffCreate,
    session: AsyncSession = Depends(get_session),
):
    conversation = await _get_or_404(session, conversation_id)
    return await svc.create_handoff(session, conversation, body.reason)