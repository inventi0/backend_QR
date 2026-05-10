import asyncio
import os
import httpx

async def get_available_tariffs():
    # Пробуем эндпоинт получения тарифов Платформы
    url = f"{os.getenv('YANDEX_DELIVERY_BASE_URL')}/api/b2b/platform/tariffs"
    headers = {
        "Authorization": f"Bearer {os.getenv('YANDEX_DELIVERY_TOKEN')}",
        "Content-Type": "application/json"
    }
    
    # Для получения тарифов часто нужно передать точку А и точку Б
    payload = {
        "source": {'platform_station': {'platform_id': os.getenv('YANDEX_DELIVERY_SOURCE_STATION_ID')}},
        "destination": {'address': 'Москва, ул. Арбат, 1'}
    }
    
    async with httpx.AsyncClient() as client:
        print(f"--- Requesting available tariffs from {url} ---")
        resp = await client.post(url, headers=headers, json=payload)
        if resp.status_code == 200:
            print(f"✅ AVAILABLE TARIFFS: {resp.json()}")
        else:
            print(f"❌ FAILED to get tariffs: {resp.status_code} | {resp.text}")

if __name__ == "__main__":
    asyncio.run(get_available_tariffs())
