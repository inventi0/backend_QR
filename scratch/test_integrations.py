import asyncio
import os
from app.delivery.yandex import YandexDeliveryClient

async def test_yandex():
    client = YandexDeliveryClient()
    try:
        # Пытаемся получить список ПВЗ для Москвы
        await client.search_pickup_points("Москва")
        print("Yandex Connection SUCCESS")
    except Exception as e:
        print(f"Yandex FAILED: {e}")

async def test_s3():
    import aiobotocore.session
    session = aiobotocore.session.get_session()
    async with session.create_client(
        's3', 
        aws_access_key_id=os.getenv('S3_ACCESS_KEY'),
        aws_secret_access_key=os.getenv('S3_SECRET_KEY'),
        endpoint_url=os.getenv('S3_ENDPOINT_URL')
    ) as client:
        try:
            await client.list_buckets()
            print("S3 Connection SUCCESS")
        except Exception as e:
            print(f"S3 FAILED: {e}")

async def test_calculate():
    client = YandexDeliveryClient()
    try:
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
        res = await client.calculate_price(
            source=source, 
            destination=dest, 
            items=items, 
            tariff='pickup'
        )
        print(f"CALCULATION SUCCESS: {res}")
    except Exception as e:
        print(f"CALCULATION FAILED: {e}")

async def main():
    print("--- Testing Integrations ---")
    await test_yandex()
    await test_calculate()
    await test_s3()
    print("---------------------------")

if __name__ == "__main__":
    asyncio.run(main())
