import asyncio
import os
import httpx

async def test_moscow_calc():
    url = "https://b2b.taxi.yandex.net/api/b2b/platform/pricing-calculator"
    headers = {
        "Authorization": f"Bearer {os.getenv('YANDEX_DELIVERY_TOKEN')}",
        "Content-Type": "application/json"
    }
    
    target_id = os.getenv('YANDEX_DELIVERY_SOURCE_STATION_ID')
    
    # Пробуем разные способы указания ID склада
    payloads = [
        # Вариант A: station_id (без platform)
        {
            "source": {"station_id": target_id},
            "destination": {"address": "Москва, ул. Арбат, 1"},
            "items": [{"name": "Тест", "count": 1, "physical_dims": {"weight_gross": 500, "dx": 20, "dy": 15, "dz": 5}}],
            "tariff": "self_pickup"
        },
        # Вариант B: platform_station_id (мы его пробовали, но вдруг...)
        {
            "source": {"platform_station_id": target_id},
            "destination": {"address": "Москва, ул. Арбат, 1"},
            "items": [{"name": "Тест", "count": 1, "physical_dims": {"weight_gross": 500, "dx": 20, "dy": 15, "dz": 5}}],
            "tariff": "self_pickup"
        }
    ]
    
    for i, p in enumerate(payloads):
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, headers=headers, json=p)
            print(f"Result for Variant {i}: {resp.status_code} | {resp.text}")

if __name__ == "__main__":
    asyncio.run(test_moscow_calc())
