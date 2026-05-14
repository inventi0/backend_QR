import asyncio
import os
import httpx

async def test_address_to_address():
    url = "https://b2b.taxi.yandex.net/api/b2b/platform/pricing-calculator"
    headers = {
        "Authorization": f"Bearer {os.getenv('YANDEX_DELIVERY_TOKEN')}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "source": {"address": "Москва, ул. Ленина, 1"}, # ОТПРАВИТЕЛЬ ТОЖЕ АДРЕСОМ
        "destination": {"address": "Москва, ул. Арбат, 1"}, # ПОЛУЧАТЕЛЬ АДРЕСОМ
        "items": [{"name": "Тест", "count": 1, "physical_dims": {"weight_gross": 500, "dx": 20, "dy": 15, "dz": 5}}],
        "tariff": "courier" # Пробуем courier для начала
    }
    
    async with httpx.AsyncClient() as client:
        print(f"--- Testing Address-to-Address on B2B Platform at {url} ---")
        resp = await client.post(url, headers=headers, json=payload)
        if resp.status_code == 200:
            print(f"✅ SUCCESS: {resp.json()}")
        else:
            print(f"❌ FAILED: {resp.status_code} | {resp.text}")

if __name__ == "__main__":
    asyncio.run(test_address_to_address())
