import asyncio
import os
import httpx

async def test_express_api():
    # Используем Экспресс-API, который не требует ID склада
    url = "https://b2b.taxi.yandex.net/b2b/cargo/integration/v2/offers/calculate"
    headers = {
        "Authorization": f"Bearer {os.getenv('YANDEX_DELIVERY_TOKEN')}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "route_points": [
            {
                "id": 1,
                "fullname": "Москва, ул. Ленина, 1", # Адрес ОТПРАВКИ (ваш гипотетический склад)
                "type": "source"
            },
            {
                "id": 2,
                "fullname": "Москва, ул. Арбат, 1", # Адрес ПОЛУЧЕНИЯ (клиент)
                "type": "destination"
            }
        ],
        "items": [
            {
                "size": {"length": 0.2, "width": 0.15, "height": 0.05},
                "weight": 0.5,
                "quantity": 1
            }
        ],
        "requirements": {
            "taxi_classes": ["express"] # Или courier
        }
    }
    
    async with httpx.AsyncClient() as client:
        print(f"--- Testing Express API at {url} ---")
        resp = await client.post(url, headers=headers, json=payload)
        if resp.status_code == 200:
            print(f"✅ SUCCESS: {resp.json()}")
        else:
            print(f"❌ FAILED: {resp.status_code} | {resp.text}")

if __name__ == "__main__":
    asyncio.run(test_express_api())
