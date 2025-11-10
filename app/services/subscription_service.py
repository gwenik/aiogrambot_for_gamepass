from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from datetime import datetime, timedelta, timezone
from app.database.models import Subscription, SubscriptionTier
from typing import Optional


class SubscriptionService:
    TIER_PRICES = {
        SubscriptionTier.FREE: 0.0,
        SubscriptionTier.BASIC: 9.99,
        SubscriptionTier.PREMIUM: 19.99,
        SubscriptionTier.ULTIMATE: 39.99
    }

    TIER_DURATION_DAYS = {
        SubscriptionTier.FREE: None,
        SubscriptionTier.BASIC: 30,
        SubscriptionTier.PREMIUM: 30,
        SubscriptionTier.ULTIMATE: 30
    }

    @staticmethod
    async def get_active_subscription(session: AsyncSession, user_id: int) -> Optional[Subscription]:
        result = await session.execute(
            select(Subscription).where(
                and_(
                    Subscription.user_id == user_id,
                    Subscription.is_active == True
                )
            ).order_by(Subscription.created_at.desc())
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def create_subscription(session: AsyncSession, user_id: int, tier: SubscriptionTier) -> Subscription:
        existing = await SubscriptionService.get_active_subscription(session, user_id)
        if existing:
            existing.is_active = False
            await session.commit()

        duration_days = SubscriptionService.TIER_DURATION_DAYS.get(tier)
        end_date = datetime.now(timezone.utc) + timedelta(days=duration_days) if duration_days else None

        subscription = Subscription(
            user_id=user_id,
            tier=tier,
            end_date=end_date,
            is_active=True
        )
        session.add(subscription)
        await session.commit()
        await session.refresh(subscription)
        return subscription

    @staticmethod
    async def deactivate_subscription(session: AsyncSession, subscription_id: int) -> bool:
        result = await session.execute(select(Subscription).where(Subscription.id == subscription_id))
        subscription = result.scalar_one_or_none()
        if subscription:
            subscription.is_active = False
            await session.commit()
            return True
        return False

    @staticmethod
    async def check_expired_subscriptions(session: AsyncSession):
        now = datetime.now(timezone.utc)
        result = await session.execute(
            select(Subscription).where(
                and_(
                    Subscription.is_active == True,
                    Subscription.end_date < now
                )
            )
        )
        expired = result.scalars().all()
        for sub in expired:
            sub.is_active = False
        if expired:
            await session.commit()

    @staticmethod
    def get_tier_price(tier: SubscriptionTier) -> float:
        return SubscriptionService.TIER_PRICES.get(tier, 0.0)

    @staticmethod
    async def get_user_subscriptions(session: AsyncSession, user_id: int):
        result = await session.execute(
            select(Subscription).where(Subscription.user_id == user_id).order_by(Subscription.created_at.desc())
        )
        return result.scalars().all()

