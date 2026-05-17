from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx
import os

app = FastAPI(title="Orders API")

INVENTORY_SERVICE_URL = os.getenv(
    "INVENTORY_SERVICE_URL",
    "http://inventory-service:5000"
)

class Order(BaseModel):
    id: str
    product_id: str
    quantity: int

orders_db = {}

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/orders")
async def create_order(order: Order):

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{INVENTORY_SERVICE_URL}/reserve",
                json={
                    "product_id": order.product_id,
                    "quantity": order.quantity
                },
                timeout=5.0,
            )

        if resp.status_code != 200:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "Inventory reservation failed",
                    "inventory_response": resp.text
                }
            )

    except httpx.RequestError as e:
        raise HTTPException(
            status_code=503,
            detail=f"Inventory service unreachable: {str(e)}"
        )

    orders_db[order.id] = order.dict()
    return {"message": "order created", "order": order}

@app.get("/orders/{order_id}")
async def get_order(order_id: str):
    order = orders_db.get(order_id)

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return order