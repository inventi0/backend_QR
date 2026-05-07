import os
import httpx
from typing import Optional, Dict, Any
from app.logging_config import app_logger

class AlfaPayError(Exception):
    def __init__(self, message: str, code: Optional[str] = None):
        super().__init__(message)
        self.code = code

class AlfaPayClient:
    def __init__(self, token: Optional[str] = None, base_url: Optional[str] = None):
        self.token = token or os.getenv("ALFA_PAY_TOKEN")
        self.base_url = (base_url or os.getenv("ALFA_PAY_BASE_URL", "https://payment.alfabank.ru/payment/rest/")).rstrip('/')
        
    async def _request(self, method: str, endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
        # В некоторых версиях API Альфы токен передается в параметрах как 'token'
        # В других — в заголовках. Для начала добавим и туда, и туда для универсальности.
        params["token"] = self.token
        
        async with httpx.AsyncClient() as client:
            try:
                url = f"{self.base_url}/{endpoint.lstrip('/')}"
                response = await client.post(url, data=params, timeout=20.0)
                data = response.json()
                
                if data.get("errorCode") and int(data["errorCode"]) != 0:
                    app_logger.error(f"AlfaPay Error: {data.get('errorMessage')} (code: {data.get('errorCode')})")
                    raise AlfaPayError(data.get("errorMessage"), data.get("errorCode"))
                
                return data
            except httpx.RequestError as exc:
                app_logger.error(f"Network error while requesting AlfaPay: {str(exc)}")
                raise AlfaPayError(f"Network error: {str(exc)}")
            except Exception as e:
                app_logger.error(f"Unexpected error in AlfaPay request: {str(e)}")
                raise AlfaPayError(f"System error: {str(e)}")

    async def register_order(
        self, 
        order_number: str, 
        amount_kop: int, 
        return_url: str, 
        description: str = ""
    ) -> Dict[str, Any]:
        """
        Регистрация заказа в системе Альфа-банка.
        amount_kop: сумма в копейках.
        """
        params = {
            "orderNumber": order_number,
            "amount": amount_kop,
            "returnUrl": return_url,
            "description": description,
            "currency": 643, # RUB
        }
        return await self._request("POST", "register.do", params)

    async def get_order_status(self, order_id: str) -> Dict[str, Any]:
        """
        Проверка статуса заказа.
        order_id: внутренний ID заказа в системе Альфы.
        """
        params = {"orderId": order_id}
        return await self._request("POST", "getOrderStatus.do", params)
