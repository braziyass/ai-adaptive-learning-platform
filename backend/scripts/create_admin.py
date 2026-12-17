"""Seed the default organization, the admin account and the public demo accounts.

Runs on every start (see render.yaml) and is idempotent: an account whose
e-mail already exists is left untouched.

Set SEED_DEMO_ACCOUNTS=false to skip the public demo accounts.
"""

import asyncio
import os

from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.infrastructure.auth.password import hash_password
from app.infrastructure.db.models.enums import RoleEnum
from app.infrastructure.db.models.organization import Organization
from app.infrastructure.db.models.student import Student
from app.infrastructure.db.models.teacher import Teacher
from app.infrastructure.db.models.user import User


ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@example.com")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "adminpass123")

SEED_DEMO_ACCOUNTS = os.environ.get("SEED_DEMO_ACCOUNTS", "true").strip().lower() not in {"0", "false", "no", "off"}

# Public demo accounts, listed on the login page and in the README.
DEMO_PASSWORD = "password"
DEMO_ACCOUNTS = [
    {"email": "admin@gmail.com", "first_name": "Demo", "last_name": "Admin", "role": RoleEnum.administrator},
    {"email": "teacher@gmail.com", "first_name": "Demo", "last_name": "Teacher", "role": RoleEnum.teacher},
    {"email": "student@gmail.com", "first_name": "Demo", "last_name": "Student", "role": RoleEnum.student},
]


async def _get_or_create_default_org(session) -> Organization:
    result = await session.execute(select(Organization).where(Organization.slug == "default"))
    org = result.scalars().first()
    if org is None:
        org = Organization(name="Default Organization", slug="default")
        session.add(org)
        await session.flush()
    return org


async def _ensure_user(session, org: Organization, *, email: str, password: str, first_name: str, last_name: str, role: RoleEnum) -> None:
    result = await session.execute(select(User).where(User.email == email))
    if result.scalars().first() is not None:
        print(f"User already exists, skipped: {email}")
        return

    user = User(
        organization_id=org.id,
        first_name=first_name,
        last_name=last_name,
        email=email,
        password=hash_password(password),
        role=role,
    )
    session.add(user)
    await session.flush()

    # Teachers and students need their profile row to use their dashboards.
    if role == RoleEnum.teacher:
        session.add(Teacher(user_id=user.id))
    elif role == RoleEnum.student:
        session.add(Student(user_id=user.id, current_level=1, placement_score=0, points=0))

    print(f"Created {role.value} user: {email}")


async def main():
    async with AsyncSessionLocal() as session:
        org = await _get_or_create_default_org(session)

        await _ensure_user(
            session,
            org,
            email=ADMIN_EMAIL,
            password=ADMIN_PASSWORD,
            first_name="Admin",
            last_name="User",
            role=RoleEnum.administrator,
        )

        if SEED_DEMO_ACCOUNTS:
            for account in DEMO_ACCOUNTS:
                await _ensure_user(session, org, password=DEMO_PASSWORD, **account)

        await session.commit()


if __name__ == "__main__":
    asyncio.run(main())
