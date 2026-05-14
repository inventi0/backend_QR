import asyncio
import os
import httpx

async def get_random_moscow_pvz():
    url = "https://b2b.taxi.yandex.net/api/b2b/platform/pickup-points/list"
    headers = {
        "Authorization": f"Bearer {os.getenv('YANDEX_DELIVERY_TOKEN')}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "type": "pickup_point",
        "address_query": "Москва, ул. Арбат"
    }
    
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, headers=headers, json=payload)
        if resp.status_code == 200:
            points = resp.json().get("points", [])
            if points:
                print(f"Found PVZ: {points[0]['id']} at {points[0]['address']}")
                return points[0]['id']
    return None

async def test_pvz_to_pvz(dest_pvz_id):
    url = "https://b2b.taxi.yandex.net/api/b2b/platform/pricing-calculator"
    headers = {
        "Authorization": f"Bearer {os.getenv('YANDEX_DELIVERY_TOKEN')}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "source": {"platform_station_id": os.getenv('YANDEX_DELIVERY_SOURCE_STATION_ID')},
        "destination": {"platform_station_id": dest_pvz_id}, # ТЕПЕРЬ ТУТ ТОЖЕ ID
        "items": [{"name": "Тест", "count": 1, "physical_dims": {"weight_gross": 500, "dx": 20, "dy": 15, "dz": 5}}],
        "tariff": "self_pickup"
    }
    
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, headers=headers, json=payload)
        print(f"Result for PVZ-to-PVZ: {resp.status_code} | {resp.text}")

async def main():
    print("--- Searching for a test PVZ ---")
    pvz_id = await get_random_moscow_pvz()
    if pvz_id:
        print(f"--- Testing calculation to PVZ {pvz_id} ---")
        await test_pvz_to_pvz(pvz_id)
    else:
        print("Could not find a test PVZ.")

if __name__ == "__main__":
    asyncio.run(main())
