import os
import uuid
import httpx
from typing import Optional, List, Any, Dict
from datetime import datetime, timezone, timedelta
from app.logging_config import app_logger


class YandexDeliveryError(Exception):
    def __init__(self, message: str, code: Optional[str] = None, response_text: Optional[str] = None):
        super().__init__(message)
        self.code = code
        self.response_text = response_text


class YandexDeliveryClient:
    def __init__(
        self,
        token: Optional[str] = None,
        cabinet_id: Optional[str] = None,
        base_url: Optional[str] = None
    ):
        self.token = token or os.getenv("YANDEX_DELIVERY_TOKEN")
        self.cabinet_id = cabinet_id or os.getenv("YANDEX_DELIVERY_CABINET_ID")
        self.base_url = (base_url or os.getenv("YANDEX_DELIVERY_BASE_URL", "https://b2b-authproxy.taxi.yandex.net")).rstrip('/')
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    async def _handle_response(self, response: httpx.Response) -> dict:
        try:
            data = response.json()
        except Exception:
            data = {}

        app_logger.info(f"Yandex API Response: {response.status_code} | size={len(response.content)} bytes")

        if response.status_code >= 400:
            raw_text = response.text
            if raw_text.strip().startswith(("<!DOCTYPE", "<html")):
                friendly = (
                    "[Яндекс временно заблокировал IP сервера (SmartCaptcha 403). "
                    "Попробуйте через 30-60 минут.]"
                )
                app_logger.error(f"Yandex SmartCaptcha block {response.status_code} on {response.url}")
                raise YandexDeliveryError(message=friendly, code="smartcaptcha_block", response_text=raw_text)

            code = data.get("code") or data.get("error", {}).get("code") or str(response.status_code)
            message = data.get("message") or data.get("error", {}).get("message") or raw_text
            app_logger.error(
                f"Yandex API Error {response.status_code} | code={code} | "
                f"message={message} | raw={raw_text[:2000]}"
            )
            raise YandexDeliveryError(
                message=f"{message}",
                code=code,
                response_text=raw_text
            )

        return data

    async def _post(self, endpoint: str, data: dict) -> dict:
        app_logger.info(f"Yandex API Request: POST {endpoint} | payload={data}")
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.base_url}{endpoint}",
                    json=data,
                    headers=self.headers,
                    timeout=30.0
                )
                return await self._handle_response(response)
            except httpx.RequestError as exc:
                app_logger.error(f"Network error while requesting Yandex: {str(exc)}")
                raise

    async def _get(self, endpoint: str, params: Optional[dict] = None) -> dict:
        app_logger.info(f"Yandex API Request: GET {endpoint} | params={params}")
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.base_url}{endpoint}",
                    params=params,
                    headers=self.headers,
                    timeout=30.0
                )
                return await self._handle_response(response)
            except httpx.RequestError as exc:
                app_logger.error(f"Network error while requesting Yandex: {str(exc)}")
                raise

    async def calculate_price(self, source: dict, destination: dict, items: List[dict], **kwargs) -> dict:
        """
        Получить список доступных ПВЗ (пунктов выдачи).
        POST /api/b2b/platform/pickup-points/list
        """
        data = {
            "source": source,
            "destination": destination,
            "items": items
        }
        # Добавляем дополнительные параметры (например, tariff)
        data.update(kwargs)
        
        return await self._post("/api/b2b/platform/pricing-calculator", data)

    # ──────────────────────────────────────────────
    # Создание заявки (ПВЗ → ПВЗ)
    # ──────────────────────────────────────────────
    async def create_offer(
        self, 
        source_station_id: str, 
        destination_station_id: str, 
        items: List[dict], 
        recipient_info: dict,
        places: Optional[List[dict]] = None,
    ) -> dict:
        """
        Создание заявки (получение офферов) в B2B платформе по схеме ПВЗ -> ПВЗ.
        """
        import uuid
        from datetime import datetime, timezone, timedelta

        # 1. Интервалы забора (дроп-оффа): завтра, с 07:00 до 15:00 UTC (10:00-18:00 МСК)
        now_utc = datetime.now(timezone.utc)
        tomorrow = now_utc + timedelta(days=1)
        interval_from = tomorrow.replace(hour=7, minute=0, second=0, microsecond=0).strftime("%Y-%m-%dT%H:%M:%S.000000Z")
        interval_to   = tomorrow.replace(hour=15, minute=0, second=0, microsecond=0).strftime("%Y-%m-%dT%H:%M:%S.000000Z")

        # 2. Определение ID склада (источника)
        source_id = source_station_id or os.getenv("YANDEX_DELIVERY_SOURCE_STATION_ID", "0004ccff-edea-46fa-a1c0-30c34178fb0c")
        if source_id == "fbed3aa1-2cc6-4370-ab4d-59c5cc9bb924":
            source_id = "0004ccff-edea-46fa-a1c0-30c34178fb0c"

        # 3. Payload строго по схеме ПВЗ -> ПВЗ
        data = {
            "source": {
                "type": "platform_station",
                "platform_station": {
                    "platform_id": source_id
                },
                "interval_utc": {
                    "from": interval_from,
                    "to": interval_to
                }
            },
            "destination": {
                "type": "platform_station",
                "platform_station": {
                    "platform_id": destination_station_id
                }
            },
            "recipient_info": {
                "first_name": recipient_info.get("first_name", "Клиент"),
                "last_name": recipient_info.get("last_name", ""),
                "phone": recipient_info.get("phone", "")
            },
            "items": items,
            "places": places or [],
            "last_mile_policy": "self_pickup",
            "billing_info": {
                "payment_method": "already_paid"
            },
            "recipient_info": recipient_info or {},
            "info": {
                "operator_request_id": str(uuid.uuid4()),
                "operator_comment": "Order via qreate.space"
            }
        }
        
        app_logger.info(f"Yandex create_offer (PVZ-to-PVZ) payload: {data}")
        return await self._post("/api/b2b/platform/offers/create", data)

    async def confirm_offer(self, offer_id: str) -> dict:
        """Подтверждение оффера."""
        data = {"offer_id": offer_id}
        return await self._post("/api/b2b/platform/offers/confirm", data)

    async def get_request_info(self, request_id: str) -> dict:
        """Получение информации о заявке."""
        params = {"request_id": request_id}
        return await self._get("/api/b2b/platform/request/info", params)

    async def get_request_history(self, request_id: str) -> dict:
        """История статусов заявки."""
        params = {"request_id": request_id}
        return await self._get("/api/b2b/platform/request/history", params)

    async def search_pickup_points(self, city: str, type: str = "pickup_point") -> dict:
        """
        Поиск пунктов выдачи заказов (ПВЗ).
        """
        data = {
            "type": type,
            "address_query": city
        }
        return await self._post("/api/b2b/platform/pickup-points/list", data)
