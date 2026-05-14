import asyncio
import os
import httpx

async def test_simplified_structure():
    url = "https://b2b.taxi.yandex.net/api/b2b/platform/pricing-calculator"
    headers = {
        "Authorization": f"Bearer {os.getenv('YANDEX_DELIVERY_TOKEN')}",
        "Content-Type": "application/json"
    }
    
    # Попробуем упростить и source, и destination
    payloads = [
        # Вариант 1: destination как строка
        {
            "source": {"platform_station": {"platform_id": os.getenv('YANDEX_DELIVERY_SOURCE_STATION_ID')}},
            "destination": "Москва, ул. Арбат, 1",
            "items": [{"name": "Тест", "count": 1, "physical_dims": {"weight_gross": 500, "dx": 20, "dy": 15, "dz": 5}}],
            "tariff": "self_pickup"
        },
        # Вариант 2: platform_station_id напрямую
        {
            "source": {"platform_station_id": os.getenv('YANDEX_DELIVERY_SOURCE_STATION_ID')},
            "destination": {"address": "Москва, ул. Арбат, 1"},
            "items": [{"name": "Тест", "count": 1, "physical_dims": {"weight_gross": 500, "dx": 20, "dy": 15, "dz": 5}}],
            "tariff": "self_pickup"
        }
    ]
    
    for i, p in enumerate(payloads):
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, headers=headers, json=p)
            print(f"Result for Variant {i+1}: {resp.status_code} | {resp.text}")

if __name__ == "__main__":
    asyncio.run(test_simplified_structure())
