import asyncio
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import delete

from app.db.models import (
    Conversation,
    Customer,
    Handoff,
    Message,
    Order,
    OrderItem,
    Product,
)
from app.db.session import SessionLocal, engine

PRODUCTS = [
    ("HP-100", "Wireless Headphones", "Over-ear Bluetooth headphones, 30h battery", "89.99", 40, {"color": "black"}),
    ("KB-200", "Mechanical Keyboard", "Compact 75% layout, hot-swappable switches", "109.00", 25, {"layout": "ISO-DE"}),
    ("MS-300", "Ergonomic Mouse", "Vertical wireless mouse", "39.50", 60, {"color": "grey"}),
    ("MN-400", "27 Inch Monitor", "QHD IPS display, USB-C", "299.00", 12, {"resolution": "2560x1440"}),
    ("CB-500", "USB-C Cable 2m", "Braided charging and data cable", "12.90", 200, {}),
    ("LP-600", "Laptop Stand", "Adjustable aluminium stand", "45.00", 0, {"material": "aluminium"}),
]

CUSTOMERS = [
    ("anna.schmidt@example.com", "Anna Schmidt", "de"),
    ("ben.carter@example.com", "Ben Carter", "en"),
    ("priya.nair@example.com", "Priya Nair", "en"),
]

ORDERS = [
    (0, "delivered", "DHL-1000123", 20, [("HP-100", 1), ("CB-500", 2)]),
    (0, "shipped", "DHL-1000456", 3, [("KB-200", 1)]),
    (1, "placed", None, 1, [("MN-400", 1), ("CB-500", 1)]),
    (1, "cancelled", None, 12, [("LP-600", 1)]),
    (2, "delivered", "DPD-2000789", 35, [("MS-300", 2)]),
    (2, "shipped", "DPD-2000999", 5, [("HP-100", 1), ("MS-300", 1)]),
]


async def seed():
    now = datetime.now(timezone.utc)

    async with SessionLocal() as session:
        for model in (Handoff, Message, Conversation, OrderItem, Order, Product, Customer):
            await session.execute(delete(model))

        products = {}
        for sku, name, description, price, stock, attributes in PRODUCTS:
            products[sku] = Product(
                id=uuid.uuid4(), sku=sku, name=name, description=description,
                price=Decimal(price), stock=stock, attributes=attributes,
            )
        session.add_all(products.values())

        customers = [
            Customer(id=uuid.uuid4(), email=email, full_name=name, preferred_language=lang)
            for email, name, lang in CUSTOMERS
        ]
        session.add_all(customers)
        await session.flush()

        orders = []
        for customer_idx, status, tracking, days_ago, items in ORDERS:
            order = Order(
                id=uuid.uuid4(),
                customer_id=customers[customer_idx].id,
                status=status,
                tracking_number=tracking,
                placed_at=now - timedelta(days=days_ago),
                total=sum(products[sku].price * qty for sku, qty in items),
            )
            session.add(order)
            await session.flush()
            for sku, qty in items:
                session.add(OrderItem(
                    id=uuid.uuid4(), order_id=order.id,
                    product_id=products[sku].id, quantity=qty,
                    unit_price=products[sku].price,
                ))
            orders.append(order)

        conversation = Conversation(
            id=uuid.uuid4(), customer_id=customers[1].id, status="waiting_for_human"
        )
        session.add(conversation)
        await session.flush()
        session.add_all([
            Message(id=uuid.uuid4(), conversation_id=conversation.id,
                    role="customer", content="I want to cancel my monitor order."),
            Message(id=uuid.uuid4(), conversation_id=conversation.id,
                    role="agent", content="I can't cancel orders myself, so I'm passing you to a colleague."),
        ])
        session.add(Handoff(
            id=uuid.uuid4(), conversation_id=conversation.id,
            reason="Customer requested an order cancellation", status="open",
        ))

        await session.commit()

        print("Seeded:")
        for c in customers:
            print(f"  customer  {c.id}  {c.email}")
        for o in orders:
            print(f"  order     {o.id}  {o.status}  {o.total}")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())