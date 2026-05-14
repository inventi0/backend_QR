import asyncio
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

async def list_stations():
    url = "https://b2b.taxi.yandex.net/api/b2b/platform/pickup-points/list"
    headers = {
        "Authorization": f"Bearer {os.getenv('YANDEX_DELIVERY_TOKEN')}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "type": "pickup_point"
    }
    
    async with httpx.AsyncClient() as client:
        print("--- Fetching all stations ---")
        resp = await client.post(url, headers=headers, json=payload)
        if resp.status_code == 200:
            points = resp.json().get("points", [])
            print(f"Found {len(points)} stations.")
            for p in points[:10]: # Show first 10
                print(f"ID: {p['id']} | Name: {p.get('name')} | Address: {p.get('address')}")
        else:
            print(f"FAILED: {resp.status_code} | {resp.text}")

if __name__ == "__main__":
    asyncio.run(list_stations())
