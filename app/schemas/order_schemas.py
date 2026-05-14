from typing import List, Optional, Literal
from datetime import datetime
from pydantic import BaseModel, Field, conint

from app.schemas.product_schemas import ProductMini


class OrderItemCreateIn(BaseModel):
    product_id: int
    quantity: conint(ge=1) = 1

class OrderCreateIn(BaseModel):
    items: List[OrderItemCreateIn] = Field(..., min_items=1)

    # Покупка для себя (True) или в подарок (False).
    # Если True — все продукты из заказа сразу привязываются к покупателю.
    # Если False — продукты остаются свободными; получатель сканирует QR на футболке.
    for_myself: bool = True

    # Delivery info
    contact_info: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    delivery_address: Optional[str] = None
    zip_code: Optional[str] = None
    use_yandex_delivery: bool = False
    # ПВЗ назначения (platform_id из Яндекс Доставки)
    destination_station_id: Optional[str] = None

class OrderDeliveryUpdateIn(BaseModel):
    contact_info: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    delivery_address: Optional[str] = None
    zip_code: Optional[str] = None

class OrderItemOut(BaseModel):
    id: int
    quantity: conint(ge=1)
    amount: conint(ge=0)
    product: ProductMini

    class Config:
        from_attributes = True
        orm_mode = True

class OrderOut(BaseModel):
    id: int
    created_at: datetime
    status: str
    user_id: int
    total_amount: conint(ge=0)
    
    # Delivery info
    contact_info: Optional[str]
    country: Optional[str]
    city: Optional[str]
    first_name: Optional[str]
    last_name: Optional[str]
    delivery_address: Optional[str]
    zip_code: Optional[str]
    
    # Yandex Delivery info
    yandex_request_id: Optional[str] = None
    yandex_status: Optional[str] = None
    yandex_offer_id: Optional[str] = None
    yandex_error: Optional[str] = None
    delivery_cost: conint(ge=0) = 0
    
    items: List[OrderItemOut]

    class Config:
        from_attributes = True
        orm_mode = True

class OrderItemAddIn(BaseModel):
    product_id: int
    quantity: conint(ge=1) = 1

class OrderItemUpdateIn(BaseModel):
    quantity: conint(ge=1)

class OrderUpdateIn(BaseModel):
    status: Literal[
        "pending",
        "processing",
        "paid",
        "shipped",
        "completed",
        "cancelled",
        "refunded",
    ]