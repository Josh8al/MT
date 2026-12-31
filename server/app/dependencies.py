import uuid

from fastapi import Header


async def get_current_customer_id(current_customer_id: uuid.UUID = Header()) -> uuid.UUID:
    return current_customer_id