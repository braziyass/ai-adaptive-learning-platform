import asyncio
import os

from app.core.database import AsyncSessionLocal
from app.infrastructure.auth.password import hash_password
from app.infrastructure.db.models.organization import Organization
from app.infrastructure.db.models.user import User
from sqlalchemy import select


ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@example.com")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "adminpass123")


async def main():
    async with AsyncSessionLocal() as session:
        # check existing
        stmt = select(User).where(User.email == ADMIN_EMAIL)
        result = await session.execute(stmt)
        user = result.scalars().first()
        if user:
            print(f"Admin user already exists: {ADMIN_EMAIL}")
            return

        org_stmt = select(Organization).where(Organization.slug == "default")
        org_result = await session.execute(org_stmt)
        org = org_result.scalars().first()
        if org is None:
            org = Organization(name="Default Organization", slug="default")
            session.add(org)
            await session.flush()

        u = User(
            organization_id=org.id,
            first_name="Admin",
            last_name="User",
            email=ADMIN_EMAIL,
            password=hash_password(ADMIN_PASSWORD),
            role="administrator",
        )
        session.add(u)
        await session.commit()
        print(f"Created admin user: {ADMIN_EMAIL}")


if __name__ == "__main__":
    asyncio.run(main())
