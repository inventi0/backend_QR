import asyncio
import os
import httpx
import json

async def test_numeric_tariffs():
    url = f"{os.getenv('YANDEX_DELIVERY_BASE_URL')}/api/b2b/platform/pricing-calculator"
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
    
    for t_val in [1, 2, 3, 4, 5]:
        payload = {
            "source": source,
            "destination": dest,
            "items": items,
            "tariff": t_val # ПЕРЕДАЕМ КАК ЧИСЛО
        }
        
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, headers=headers, json=payload)
            if resp.status_code == 200:
                print(f"✅ SUCCESS with NUMERIC tariff: {t_val} -> {resp.json()}")
                return
            else:
                # print(f"❌ FAILED with NUMERIC {t_val}: {resp.text}")
                pass

    print("--- Numeric brute-force finished. No luck. ---")

if __name__ == "__main__":
    asyncio.run(test_numeric_tariffs())
