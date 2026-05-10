import asyncio
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

async def find_dropoff():
    url = "https://b2b.taxi.yandex.net/api/b2b/platform/pickup-points/list"
    headers = {
        "Authorization": f"Bearer {os.getenv('YANDEX_DELIVERY_TOKEN')}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "type": "pickup_point"
    }
    
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, headers=headers, json=payload)
        if resp.status_code == 200:
            points = resp.json().get("points", [])
            for p in points:
                if p.get('available_for_dropoff'):
                    print(f"FOUND DROPOFF STATION: {p['id']} | {p.get('name')} | {p.get('address', {}).get('full_address')}")
                    return
            print("No dropoff stations found.")
        else:
            print(f"FAILED: {resp.status_code} | {resp.text}")

if __name__ == "__main__":
    asyncio.run(find_dropoff())
