import os
from fastapi import APIRouter, HTTPException, Request, Depends
from pydantic import BaseModel
from yookassa import Payment, Configuration
from uuid import uuid4
from dotenv import load_dotenv
from app.routes.dependecies import current_user, current_superuser
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.models import Order, User

load_dotenv()

SHOP_ID = os.getenv("YOO_SHOP_ID")
SECRET_KEY = os.getenv("YOO_SECRET_KEY")

from app.payment.alfa import AlfaPayClient, AlfaPayError

payment_router = APIRouter(prefix="/payment", tags=["payment"])


class PaymentRequest(BaseModel):
    order_id: int
    amount: float


@payment_router.post("/create")
async def create_payment(
        req: PaymentRequest,
        user: User = Depends(current_user),
        session: AsyncSession = Depends(get_db)
):
    # 1. Ищем заказ
    query = (
        select(Order)
        .where(
            Order.id == req.order_id,
            Order.user_id == user.id
        )
    )

    result = await session.execute(query)
    order = result.scalar_one_or_none()

    if not order:
        raise HTTPException(404, "Order not found")

    # 2. Регистрируем платёж в Альфе
    try:
        client = AlfaPayClient()
        amount_kop = int(req.amount * 100)
        # URL, куда вернется пользователь после оплаты
        frontend_url = os.getenv("PUBLIC_FRONTEND_BASE_URL", "http://localhost:5173")
        return_url = f"{frontend_url.rstrip('/')}/payment/success"
        
        # Регистрация заказа
        alfa_resp = await client.register_order(
            order_number=f"ORD-{order.id}-{uuid4().hex[:6]}",
            amount_kop=amount_kop,
            return_url=return_url,
            description=f"Оплата заказа #{order.id}"
        )

        # 3. Сохраняем alfa_order_id (это orderId от Альфы)
        order.payment_id = alfa_resp["orderId"]
        await session.commit()

        return {
            "payment_id": alfa_resp["orderId"],
            "redirect_url": alfa_resp["formUrl"],
        }

    except AlfaPayError as e:
        raise HTTPException(400, detail=f"AlfaPay error: {str(e)}")
    except Exception as e:
        raise HTTPException(400, detail=str(e))



@payment_router.get("/callback")
async def alfa_callback(
        orderId: str,
        status: int,
        session: AsyncSession = Depends(get_db)
):
    """
    Обработка обратного вызова от Альфа-банка.
    status=1 означает успех.
    """
    if int(status) == 1:
        # Проверяем статус в Альфе для безопасности
        client = AlfaPayClient()
        alfa_status = await client.get_order_status(orderId)
        
        # 2 = Платёж завершён
        if int(alfa_status.get("orderStatus", 0)) == 2:
            query = select(Order).where(Order.payment_id == orderId)
            result = await session.execute(query)
            order = result.scalar_one_or_none()

            if order:
                order.status = "paid"
                await session.commit()
                return {"status": "success", "message": "Order marked as paid"}

    return {"status": "error", "message": "Payment failed or status invalid"}
