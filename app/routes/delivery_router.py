from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional
from app.delivery.yandex import YandexDeliveryClient, YandexDeliveryError
from app.routes.dependecies import current_user
from app.models.models import User
import os

delivery_router = APIRouter(prefix="/delivery", tags=["delivery"])

class DeliveryCalculateRequest(BaseModel):
    city: str = "Москва"
    address: Optional[str] = None
    destination_station_id: Optional[str] = None
    items: List[dict] # [{"weight": 0.5, "name": "Футболка", "quantity": 1}]
    tariff: str = "self_pickup"

@delivery_router.post("/calculate")
async def calculate_delivery(
    req: DeliveryCalculateRequest,
    user: User = Depends(current_user)
):
    """
    Расчет стоимости доставки Яндекса перед созданием заказа.
    """
    if os.getenv("ENABLE_MOCK_DELIVERY", "false").lower() == "true":
        return {
            "price": "350.00",
            "currency": "RUB",
            "delivery_time": "2-4 дня",
            "tariff": req.tariff,
            "mock": True
        }

    client = YandexDeliveryClient()
    
    # Подготовка данных для Яндекса
    yandex_items = []
    for item in req.items:
        qty = item.get("quantity", 1)
        weight_g = int(item.get("weight", 0.5) * 1000) * qty
        yandex_items.append({
            "count": qty,
            "name": item.get("name", "Товар"),
            "physical_dims": {
                "dx": 30, "dy": 20, "dz": 2 * qty,
                "weight_gross": weight_g
            }
        })

    # Источник (ваш склад)
    source_id = os.getenv("YANDEX_DELIVERY_SOURCE_STATION_ID", "0004ccff-edea-46fa-a1c0-30c34178fb0c")
    source = {
        "type": "platform_station",
        "platform_station": {
            "platform_id": source_id
        }
    }

    if req.destination_station_id:
        destination = {
            "type": "platform_station",
            "platform_station": {
                "platform_id": req.destination_station_id
            }
        }
    else:
        destination = {
            "type": "custom_location",
            "custom_location": {
                "details": {
                    "full_address": f"{req.city}, {req.address}"
                }
            }
        }

    try:
        resp = await client.calculate_price(
            source=source,
            destination=destination,
            items=yandex_items,
            tariff=req.tariff
        )
        return resp
    except YandexDeliveryError as e:
        raise HTTPException(status_code=400, detail=f"Yandex Error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@delivery_router.get("/pvz")
async def get_pvz(
    city: str = Query("Москва", description="Город для поиска ПВЗ"),
    limit: int = Query(50, description="Ограничить количество точек для отображения"),
    user: User = Depends(current_user)
):
    """
    Получение списка пунктов выдачи заказов (ПВЗ) Яндекса.
    """
    if os.getenv("ENABLE_MOCK_DELIVERY", "false").lower() == "true":
        return {
            "pickup_points": [
                {"id": "pvz_1", "address": "ул. Тестовая, 10", "name": "ПВЗ Центр"},
                {"id": "pvz_2", "address": "пр. Ленина, 50", "name": "ПВЗ Север"}
            ],
            "mock": True
        }

    client = YandexDeliveryClient()
    try:
        resp = await client.search_pickup_points(city=city)
        
        # Если точек слишком много, ограничиваем их, чтобы браузер не вис
        if "pickup_points" in resp and len(resp["pickup_points"]) > limit:
            resp["pickup_points"] = resp["pickup_points"][:limit]
            resp["note"] = f"Showing first {limit} points out of total. Use limit param to see more."
            
        return resp
    except YandexDeliveryError as e:
        raise HTTPException(status_code=400, detail=f"Yandex Error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
