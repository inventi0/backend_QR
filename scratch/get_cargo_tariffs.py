import asyncio
import os
import httpx

async def get_express_tariffs():
    # Пробуем получить тарифы для Cargo API v2
    url = "https://b2b.taxi.yandex.net/b2b/cargo/integration/v2/tariffs"
    headers = {
        "Authorization": f"Bearer {os.getenv('YANDEX_DELIVERY_TOKEN')}",
        "Accept-Language": "ru"
    }
    
    # Для тарифов нужны координаты. Возьмем центр Москвы.
    params = {
        "start_lat": 55.7558,
        "start_lon": 37.6173
    }
    
    async with httpx.AsyncClient() as client:
        print(f"--- Requesting Cargo Tariffs from {url} ---")
        resp = await client.get(url, headers=headers, params=params)
        if resp.status_code == 200:
            print(f"✅ AVAILABLE CARGO TARIFFS: {resp.json()}")
        else:
            print(f"❌ FAILED to get Cargo tariffs: {resp.status_code} | {resp.text}")

if __name__ == "__main__":
    asyncio.run(get_express_tariffs())
