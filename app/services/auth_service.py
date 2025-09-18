from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.security import (create_access_token, get_password_hash,
                               verify_password)
from app.db.models.user import User
from app.schemas.user import UserCreate, UserLogin, UserResponse


async def register_user(user_in: UserCreate, db: AsyncSession) -> UserResponse:
    result = await db.execute(select(User).where(User.email == user_in.email))
    existing_user = result.scalars().first()
    if existing_user:
        raise ValueError("Email already registered")

    result = await db.execute(select(User).where(User.username == user_in.username))
    existing_user = result.scalars().first()
    if existing_user:
        raise ValueError("Username already taken")

    new_user = User(
        email=user_in.email,
        username=user_in.username,
        hashed_password=get_password_hash(user_in.password),
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return UserResponse.model_validate(new_user, from_attributes=True)


async def login_user(user_in: UserLogin, db: AsyncSession) -> str:
    result = await db.execute(select(User).where(User.email == user_in.email))
    user = result.scalars().first()

    if not user:
        raise ValueError("Invalid email or password")

    if not verify_password(user_in.password, user.hashed_password):
        raise ValueError("Invalid email or password")

    access_token = create_access_token(data={"sub": str(user.id)})
    return access_token
