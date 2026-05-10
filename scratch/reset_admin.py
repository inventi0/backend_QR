import asyncio
import os
from sqlalchemy import select
from app.database import async_session
from app.models.models import User
from app.helpers.helpers import get_password_hash

async def force_reset_admin():
    admin_email = os.getenv("ADMIN_EMAIL", "admin@example.com")
    admin_password = os.getenv("ADMIN_PASSWORD", "Germany1337")
    
    print(f"Resetting password for {admin_email} to {admin_password}...")
    
    async with async_session() as session:
        result = await session.execute(select(User).where(User.email == admin_email))
        admin = result.scalars().first()
        
        if admin:
            admin.hashed_password = get_password_hash(admin_password)
            admin.is_superuser = True
            admin.is_active = True
            admin.is_verified = True
            await session.commit()
            print("Password updated successfully!")
        else:
            print("Admin user not found. Creating new one...")
            admin = User(
                email=admin_email,
                username="admin",
                hashed_password=get_password_hash(admin_password),
                is_superuser=True,
                is_active=True,
                is_verified=True,
                role_id=1,
            )
            session.add(admin)
            await session.commit()
            print("Admin user created successfully!")

if __name__ == "__main__":
    asyncio.run(force_reset_admin())
