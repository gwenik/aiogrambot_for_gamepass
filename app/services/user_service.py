from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.models import User


class UserService:
    @staticmethod
    async def get_or_create_user(session: AsyncSession, telegram_id: int, username: str = None, 
                                 first_name: str = None, last_name: str = None) -> User:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        user = result.scalar_one_or_none()
        
        if not user:
            user = User(
                telegram_id=telegram_id,
                username=username,
                first_name=first_name,
                last_name=last_name
            )
            session.add(user)
            await session.commit()
            await session.refresh(user)
        else:
            if username != user.username or first_name != user.first_name or last_name != user.last_name:
                user.username = username
                user.first_name = first_name
                user.last_name = last_name
                await session.commit()
                await session.refresh(user)
        
        return user

    @staticmethod
    async def get_user_by_telegram_id(session: AsyncSession, telegram_id: int) -> User | None:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_user_by_id(session: AsyncSession, user_id: int) -> User | None:
        result = await session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def update_user_balance(session: AsyncSession, user_id: int, amount: float) -> User | None:
        user = await UserService.get_user_by_id(session, user_id)
        if user:
            user.balance += amount
            await session.commit()
            await session.refresh(user)
        return user

    @staticmethod
    async def get_all_users(session: AsyncSession, limit: int = 100, offset: int = 0):
        result = await session.execute(select(User).limit(limit).offset(offset))
        return result.scalars().all()

