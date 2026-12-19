import json
import uuid

from langchain_core.tools import tool
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Conversation
from app.services import conversations as conversation_svc
from app.services import orders as order_svc
from app.services import products as product_svc


def _order_summary(order) -> dict:
    return {
        "order_id": str(order.id),
        "status": order.status,
        "total": str(order.total),
        "tracking_number": order.tracking_number,
        "placed_at": order.placed_at.isoformat(),
    }


def build_tools(session: AsyncSession, conversation: Conversation):
    customer_id = conversation.customer_id

    @tool
    async def list_my_orders(status: str | None = None) -> str:
        """List the current customer's orders, newest first.
        Optionally filter by status, for example placed, processing, shipped, delivered, cancelled."""
        orders = await order_svc.list_orders(session, customer_id, status)
        return json.dumps([_order_summary(o) for o in orders])

    @tool
    async def get_order_details(order_id: str) -> str:
        """Get one of the current customer's orders, including the items in it.
        order_id must be an order_id returned by list_my_orders."""
        try:
            parsed = uuid.UUID(order_id)
        except ValueError:
            return "Invalid order_id. Use list_my_orders to find the right one."
        order = await order_svc.get_order(session, parsed)
        if order is None or order.customer_id != customer_id:
            return "No order with that ID was found for this customer."
        data = _order_summary(order)
        data["items"] = [
            {
                "name": i.product.name,
                "sku": i.product.sku,
                "quantity": i.quantity,
                "unit_price": str(i.unit_price),
            }
            for i in order.items
        ]
        return json.dumps(data)

    @tool
    async def search_products(query: str) -> str:
        """Search the product catalog by name or description. Returns price and stock."""
        products = await product_svc.search_products(session, q=query, limit=5)
        return json.dumps(
            [
                {
                    "name": p.name,
                    "sku": p.sku,
                    "price": str(p.price),
                    "in_stock": p.stock > 0,
                    "stock": p.stock,
                    "description": p.description,
                }
                for p in products
            ]
        )

    @tool
    async def request_human_handoff(reason: str) -> str:
        """Pass the conversation to a human agent. Use this when the customer asks for
        a person, is upset, or has a problem you cannot solve with your other tools."""
        await conversation_svc.create_handoff(session, conversation, reason)
        return "A human agent has been notified and will take over."

    return [list_my_orders, get_order_details, search_products, request_human_handoff]