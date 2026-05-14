import asyncio
import os
from app.delivery.yandex import YandexDeliveryClient

async def brute_force_tariffs():
    client = YandexDeliveryClient()
    tariffs_to_try = [
        "pickup", "PICKUP", "pickup_point", "self_pickup",
        "time_interval", "TIME_INTERVAL", "next_day", "NEXT_DAY",
        "standard", "STANDARD", "courier", "COURIER",
        "1", "2", "3", "sdd", "sdd_multislot"
    ]
    
    source = {'platform_station': {'platform_id': os.getenv('YANDEX_DELIVERY_SOURCE_STATION_ID')}}
    dest = {'address': 'Москва, ул. Арбат, 1'}
    items = [{
        'name': 'Футболка', 
        'count': 1, 
        'physical_dims': {
            'weight_gross': 500, 
            'dx': 20, 'dy': 15, 'dz': 5
        }
    }]
    
    print(f"--- Brute-forcing tariffs for Station: {source['platform_station']['platform_id']} ---")
    
    for tariff in tariffs_to_try:
        try:
            res = await client.calculate_price(
                source=source, 
                destination=dest, 
                items=items, 
                tariff=tariff
            )
            print(f"✅ SUCCESS with tariff: '{tariff}' -> {res}")
            return tariff
        except Exception as e:
            # print(f"❌ FAILED with tariff: '{tariff}'")
            pass
            
    print("--- Brute-force finished. No luck. ---")

if __name__ == "__main__":
    asyncio.run(brute_force_tariffs())
