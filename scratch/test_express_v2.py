import asyncio
import os
import httpx

async def test_express_api_v2():
    url = "https://b2b.taxi.yandex.net/b2b/cargo/integration/v2/offers/calculate"
    headers = {
        "Authorization": f"Bearer {os.getenv('YANDEX_DELIVERY_TOKEN')}",
        "Content-Type": "application/json",
        "Accept-Language": "ru" # ДОБАВИЛИ ОБЯЗАТЕЛЬНЫЙ ЗАГОЛОВОК
    }
    
    payload = {
        "route_points": [
            {
                "id": 1,
                "fullname": "Москва, ул. Ленина, 1",
                "type": "source"
            },
            {
                "id": 2,
                "fullname": "Москва, ул. Арбат, 1",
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
            "taxi_classes": ["express"]
        }
    }
    
    async with httpx.AsyncClient() as client:
        print(f"--- Testing Express API v2 at {url} ---")
        resp = await client.post(url, headers=headers, json=payload)
        if resp.status_code == 200:
            print(f"✅ SUCCESS: {resp.json()}")
        else:
            print(f"❌ FAILED: {resp.status_code} | {resp.text}")

if __name__ == "__main__":
    asyncio.run(test_express_api_v2())
