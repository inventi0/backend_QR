import asyncio
import os
import httpx

async def final_brute_force():
    url = "https://b2b.taxi.yandex.net/api/b2b/platform/pricing-calculator"
    headers = {
        "Authorization": f"Bearer {os.getenv('YANDEX_DELIVERY_TOKEN')}",
        "Content-Type": "application/json"
    }
    
    # Эти тарифы чаще всего встречаются в логах B2B Платформы
    tariffs = ["COURIER", "PICKUP", "NEXT_DAY", "STANDARD", "EXPRESS", "sdd", "time_interval"]
    
    for t in tariffs:
        payload = {
            "source": {"address": "Москва, ул. Ленина, 1"},
            "destination": {"address": "Москва, ул. Арбат, 1"},
            "items": [{"name": "Тест", "count": 1, "physical_dims": {"weight_gross": 500, "dx": 20, "dy": 15, "dz": 5}}],
            "tariff": t
        }
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, headers=headers, json=payload)
            if resp.status_code == 200:
                print(f"✅ SUCCESS! Working tariff: '{t}' -> {resp.json()}")
                return
            else:
                # print(f"❌ FAILED '{t}': {resp.text}")
                pass

if __name__ == "__main__":
    asyncio.run(final_brute_force())
