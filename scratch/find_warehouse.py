import asyncio
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

async def find_warehouse():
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
            # Search for something that looks like a warehouse (station)
            for p in points:
                # Usually warehouses have 'station' in their name or type
                if "station" in str(p).lower() or "склад" in str(p).lower():
                    print(f"FOUND WAREHOUSE: {p}")
                    return
            print("No warehouse found in the first batch.")
        else:
            print(f"FAILED: {resp.status_code} | {resp.text}")

if __name__ == "__main__":
    asyncio.run(find_warehouse())
