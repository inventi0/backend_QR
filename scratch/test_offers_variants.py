# -*- coding: utf-8 -*-
import asyncio
import sys
sys.stdout.reconfigure(encoding='utf-8')
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("YANDEX_DELIVERY_TOKEN")
SOURCE_ID = os.getenv("YANDEX_DELIVERY_SOURCE_STATION_ID", "fbed3aa1-2cc6-4370-ab4d-59c5cc9bb924")
BASE_URL = "https://b2b.taxi.yandex.net"

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json",
}

COMMON = {
    "source": {
        "platform_station": {"platform_id": SOURCE_ID},
        "interval_utc": {
            "from": "2026-05-10T07:00:00.000000Z",
            "to": "2026-05-10T15:00:00.000000Z"
        }
    },
    "items": [{
        "count": 1,
        "name": "Футболка",
        "article": "sku-1",
        "physical_dims": {"dx": 30, "dy": 20, "dz": 2, "weight_gross": 500},
        "billing_details": {"unit_price": 100000, "assessed_unit_price": 100000, "nds": 0}
    }],
    "places": [{"physical_dims": {"dx": 30, "dy": 20, "dz": 2, "weight_gross": 500}}],
    "last_mile_policy": "time_interval",
    "billing_info": {"payment_method": "already_paid"},
}

CONTACT = {"first_name": "Test", "last_name": "User", "phone": "+79991234567"}

# Different destination variants to try
VARIANTS = [
    ("custom_point", {
        "custom_point": {
            "address": {"full_address": "Москва, ул. Тверская, 1"},
            "contact": CONTACT
        }
    }),
    ("address (flat)", {
        "address": {
            "full_address": "Москва, ул. Тверская, 1",
            "contact": CONTACT
        }
    }),
    ("address (nested)", {
        "address": {
            "fullAddress": "Москва, ул. Тверская, 1",
            "contact": CONTACT
        }
    }),
    ("to_point (address)", {
        "to_point": {
            "address": {"full_address": "Москва, ул. Тверская, 1"},
            "contact": CONTACT
        }
    }),
    ("point_id (courier_destination)", {
        "courier_destination": {
            "full_address": "Москва, ул. Тверская, 1",
            "contact": CONTACT
        }
    }),
]

async def main():
    async with httpx.AsyncClient(timeout=15) as client:
        for name, dest in VARIANTS:
            payload = {**COMMON, "destination": dest}
            resp = await client.post(
                f"{BASE_URL}/api/b2b/platform/offers/create",
                json=payload,
                headers=HEADERS
            )
            status_icon = "OK" if resp.status_code == 200 else "FAIL"
            print(f"{status_icon} [{resp.status_code}] Variant '{name}': {resp.text[:200]}")
            if resp.status_code == 200:
                print("=== SUCCESS! Using this variant ===")
                break

asyncio.run(main())
