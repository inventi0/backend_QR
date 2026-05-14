import asyncio
import os
import httpx

async def test_destination_variants():
    url = "https://b2b.taxi.yandex.net/api/b2b/platform/pricing-calculator"
    headers = {
        "Authorization": f"Bearer {os.getenv('YANDEX_DELIVERY_TOKEN')}",
        "Content-Type": "application/json"
    }
    
    source = {'platform_station': {'platform_id': os.getenv('YANDEX_DELIVERY_SOURCE_STATION_ID')}}
    items = [{
        'name': 'Футболка', 
        'count': 1, 
        'physical_dims': {'weight_gross': 500, 'dx': 20, 'dy': 15, 'dz': 5}
    }]
    
    # Пробуем разные варианты того, как Яндекс хочет видеть адрес
    variants = [
        {"address": "Москва, ул. Арбат, 1"}, # Плоский (мы его пробовали)
        {"type": "address", "address": "Москва, ул. Арбат, 1"}, # С типом
        {"address": {"full_address": "Москва, ул. Арбат, 1"}} # Вложенный
    ]
    
    for dest in variants:
        payload = {
            "source": source,
            "destination": dest,
            "items": items,
            "tariff": "self_pickup"
        }
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, headers=headers, json=payload)
            if resp.status_code == 200:
                print(f"✅ SUCCESS with dest variant: {dest} -> {resp.json()}")
                return
            else:
                print(f"❌ FAILED with dest {dest}: {resp.text}")

if __name__ == "__main__":
    asyncio.run(test_destination_variants())
