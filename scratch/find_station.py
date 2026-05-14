import asyncio
import os
import httpx

async def find_our_station():
    url = "https://b2b.taxi.yandex.net/api/b2b/platform/pickup-points/list"
    headers = {
        "Authorization": f"Bearer {os.getenv('YANDEX_DELIVERY_TOKEN')}",
        "Content-Type": "application/json"
    }
    
    # Ищем по ID, который дал админ
    target_id = os.getenv('YANDEX_DELIVERY_SOURCE_STATION_ID')
    
    payload = {
        "type": "pickup_point"
    }
    
    async with httpx.AsyncClient() as client:
        print(f"--- Searching for station {target_id} in Yandex list ---")
        # Мы не можем фильтровать по ID в этом методе, поэтому скачаем список (надеюсь, он не 71МБ в этот раз)
        # Или попробуем фильтр по городу, если склад в Реутове
        payload["address_query"] = "Реутов" 
        
        resp = await client.post(url, headers=headers, json=payload)
        if resp.status_code == 200:
            data = resp.json()
            points = data.get("points", [])
            for p in points:
                # Проверяем все возможные ID
                if target_id in str(p.values()):
                    print(f"🎯 FOUND IT! Full object: {p}")
                    return
            print("❌ Station not found in Reutov list.")
        else:
            print(f"❌ FAILED: {resp.status_code} | {resp.text}")

if __name__ == "__main__":
    asyncio.run(find_our_station())
