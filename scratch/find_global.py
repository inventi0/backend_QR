import asyncio
import os
import httpx

async def find_station_global():
    url = "https://b2b.taxi.yandex.net/api/b2b/platform/pickup-points/list"
    headers = {
        "Authorization": f"Bearer {os.getenv('YANDEX_DELIVERY_TOKEN')}",
        "Content-Type": "application/json"
    }
    
    target_id = os.getenv('YANDEX_DELIVERY_SOURCE_STATION_ID')
    
    # Запрос БЕЗ фильтра по адресу, чтобы увидеть всё
    payload = {
        "type": "terminal" # Пробуем тип terminal (склад) вместо pickup_point
    }
    
    async with httpx.AsyncClient() as client:
        print(f"--- Global search for station {target_id} (type: terminal) ---")
        resp = await client.post(url, headers=headers, json=payload)
        if resp.status_code == 200:
            points = resp.json().get("points", [])
            for p in points:
                if target_id in str(p.values()):
                    print(f"🎯 FOUND IT! {p}")
                    return
            print("❌ Not found as terminal. Trying as pickup_point...")
            
            payload["type"] = "pickup_point"
            resp = await client.post(url, headers=headers, json=payload)
            points = resp.json().get("points", [])
            for p in points:
                if target_id in str(p.values()):
                    print(f"🎯 FOUND IT! {p}")
                    return
            print("❌ Not found anywhere.")
        else:
            print(f"❌ FAILED: {resp.status_code} | {resp.text}")

if __name__ == "__main__":
    asyncio.run(find_station_global())
