from fastapi import FastAPI

from app.routers import conversations, customers, handoffs, orders, products, returns, policy

app = FastAPI(title="Customer Service Agent")

app.include_router(customers.router)
app.include_router(orders.router)
app.include_router(products.router)
app.include_router(conversations.router)
app.include_router(handoffs.router)
app.include_router(returns.router)
app.include_router(policy.router)

@app.get("/health")
async def health():
    return {"status": "ok"}