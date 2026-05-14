import asyncio
import os
import httpx

async def test_self_pickup():
    # Пробуем основной хост Яндекса без authproxy
    url = "https://b2b.taxi.yandex.net/api/b2b/platform/pricing-calculator"
    headers = {
        "Authorization": f"Bearer {os.getenv('YANDEX_DELIVERY_TOKEN')}",
        "Content-Type": "application/json"
    }
    
    source = {'platform_station': {'platform_id': os.getenv('YANDEX_DELIVERY_SOURCE_STATION_ID')}}
    dest = {'address': 'Москва, ул. Арбат, 1'}
    items = [{
        'name': 'Футболка', 
        'count': 1, 
        'physical_dims': {
            'weight_gross': 500, 
            'dx': 20, 'dy': 15, 'dz': 5
        }
    }]
    
    payload = {
        "source": source,
        "destination": dest,
        "items": items,
        "tariff": "self_pickup" # ПРОБУЕМ ЭТОТ ТАРИФ
    }
    
    async with httpx.AsyncClient() as client:
        print(f"--- Testing self_pickup at {url} ---")
        resp = await client.post(url, headers=headers, json=payload)
        if resp.status_code == 200:
            print(f"✅ SUCCESS: {resp.json()}")
        else:
            print(f"❌ FAILED: {resp.status_code} | {resp.text}")

if __name__ == "__main__":
    asyncio.run(test_self_pickup())
