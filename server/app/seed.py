import asyncio
import sys
from decimal import Decimal

from sqlalchemy import delete, select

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


async def reset(session) -> None:
    for model in (Handoff, Message, Conversation, OrderItem, Order, Product, Customer):
        await session.execute(delete(model))
    await session.commit()


async def seed() -> None:
    async with SessionLocal() as session:
        if "--reset" in sys.argv:
            await reset(session)
            print("Existing data deleted.")

        existing = await session.execute(select(Customer).limit(1))
        if existing.scalar_one_or_none() is not None:
            print("Data already exists. Run with --reset to wipe it and reseed.")
            return

        anna = Customer(email="anna.schmidt@example.com", full_name="Anna Schmidt", preferred_language="de")
        ravi = Customer(email="ravi.kumar@example.com", full_name="Ravi Kumar", preferred_language="en")
        maria = Customer(email="maria.lopez@example.com", full_name="Maria Lopez", preferred_language="es")
        session.add_all([anna, ravi, maria])

        headphones = Product(
            sku="HP-100", name="Wireless Headphones",
            description="Over-ear Bluetooth headphones with noise cancelling.",
            price=Decimal("89.99"), stock=25,
            attributes={"color": "black", "battery_hours": 30, "warranty_months": 24},
        )
        charger = Product(
            sku="CH-200", name="USB-C Fast Charger",
            description="65W charger with two USB-C ports.",
            price=Decimal("29.90"), stock=120,
            attributes={"watts": 65, "ports": 2},
        )
        keyboard = Product(
            sku="KB-300", name="Mechanical Keyboard",
            description="Compact 75% layout, hot-swappable switches.",
            price=Decimal("109.00"), stock=8,
            attributes={"layout": "75%", "switch": "brown"},
        )
        mouse = Product(
            sku="MS-400", name="Ergonomic Mouse",
            description="Vertical mouse that reduces wrist strain.",
            price=Decimal("39.50"), stock=0,
            attributes={"wireless": True, "dpi": 4000},
        )
        webcam = Product(
            sku="WC-500", name="1080p Webcam",
            description="Full HD webcam with built-in microphone.",
            price=Decimal("54.00"), stock=40,
            attributes={"resolution": "1080p", "fov": 90},
        )
        cable = Product(
            sku="CB-600", name="HDMI Cable 2m",
            description="High speed HDMI 2.1 cable.",
            price=Decimal("12.50"), stock=300,
            attributes={"length_m": 2, "version": "2.1"},
        )
        session.add_all([headphones, charger, keyboard, mouse, webcam, cable])
        await session.flush()  

        def make_order(customer, status, lines, tracking=None):
            order = Order(
                customer_id=customer.id,
                status=status,
                total=sum(p.price * qty for p, qty in lines),
                tracking_number=tracking,
            )
            order.items = [
                OrderItem(product_id=p.id, quantity=qty, unit_price=p.price)
                for p, qty in lines
            ]
            return order

        orders = [
            make_order(anna, "placed", [(headphones, 1), (cable, 2)]),
            make_order(anna, "shipped", [(keyboard, 1)], tracking="DHL-1Z999AA10123456784"),
            make_order(anna, "delivered", [(charger, 2)], tracking="DHL-1Z999AA10123456001"),
            make_order(ravi, "processing", [(webcam, 1), (cable, 1)]),
            make_order(ravi, "cancelled", [(mouse, 1)]),
        ]
        session.add_all(orders)

        convo = Conversation(customer_id=anna.id, status="handed_off")
        session.add(convo)
        await session.flush()
        session.add_all([
            Message(conversation_id=convo.id, role="user", content="Where is my keyboard order?"),
            Message(conversation_id=convo.id, role="assistant", content="Your keyboard has shipped. The tracking number is DHL-1Z999AA10123456784."),
            Message(conversation_id=convo.id, role="user", content="The tracking page shows no updates for 5 days. I want to speak to someone."),
        ])
        session.add(Handoff(
            conversation_id=convo.id,
            reason="Customer reports a stalled shipment and asked for a human agent.",
        ))

        open_convo = Conversation(customer_id=ravi.id, status="active")
        session.add(open_convo)

        await session.commit()

        print("\nSeed complete. Use these IDs in /docs:\n")
        print(f"Customer Anna : {anna.id}  ({anna.email})")
        print(f"Customer Ravi : {ravi.id}  ({ravi.email})")
        print(f"Customer Maria: {maria.id}  ({maria.email}, no orders)")
        print()
        for o in orders:
            print(f"Order {o.status:<11}: {o.id}")
        print()
        print(f"Conversation with handoff: {convo.id}")
        print(f"Empty conversation (Ravi): {open_convo.id}")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())