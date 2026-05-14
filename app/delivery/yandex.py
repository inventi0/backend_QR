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

    # ──────────────────────────────────────────────
    # Список ПВЗ
    # ──────────────────────────────────────────────
    async def list_pickup_points(self) -> dict:
        """
        Получить список доступных ПВЗ (пунктов выдачи).
        POST /api/b2b/platform/pickup-points/list
        """
        return await self._post("/api/b2b/platform/pickup-points/list", {})

    # ──────────────────────────────────────────────
    # Создание заявки (ПВЗ → ПВЗ)
    # ──────────────────────────────────────────────
    async def create_offer(
        self,
        source_station_id: str,
        destination_station_id: str,
        items: List[dict],
        places: Optional[List[dict]] = None,
        recipient_info: Optional[dict] = None,
        interval_from: Optional[str] = None,
        interval_to: Optional[str] = None,
    ) -> dict:
        """
        Создание заявки ПВЗ → ПВЗ.
        source = platform_station (склад отправителя)
        destination = platform_station (ПВЗ получателя)
        """
        now_utc = datetime.now(timezone.utc)
        tomorrow = now_utc + timedelta(days=1)
        default_from = tomorrow.replace(hour=7, minute=0, second=0, microsecond=0).strftime("%Y-%m-%dT%H:%M:%S.000000Z")
        default_to = tomorrow.replace(hour=15, minute=0, second=0, microsecond=0).strftime("%Y-%m-%dT%H:%M:%S.000000Z")

        delivery_day = now_utc + timedelta(days=2)
        delivery_from = delivery_day.replace(hour=7, minute=0, second=0, microsecond=0).strftime("%Y-%m-%dT%H:%M:%S.000000Z")
        delivery_to = delivery_day.replace(hour=19, minute=0, second=0, microsecond=0).strftime("%Y-%m-%dT%H:%M:%S.000000Z")

        data = {
            "source": {
                "platform_station": {
                    "platform_id": source_station_id
                },
                "interval_utc": {
                    "from": interval_from or default_from,
                    "to": interval_to or default_to
                }
            },
            "destination": {
                "type": "platform_station",
                "platform_station": {
                    "platform_id": destination_station_id
                },
                "interval_utc": {
                    "from": delivery_from,
                    "to": delivery_to
                }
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
                "comment": "PVZ-PVZ order via API"
            }
        }
        app_logger.info(f"Yandex create_offer payload: {data}")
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
