from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import uuid4
from app.database.models import Payment, PaymentStatus
from decimal import Decimal


class PaymentService:
    @staticmethod
    async def create_payment(
        session: AsyncSession,
        user_id: int,
        amount: Decimal,
        subscription_id: int = None,
        payment_method: str = "balance",
        description: str = None
    ) -> Payment:
        transaction_id = str(uuid4())
        payment = Payment(
            user_id=user_id,
            subscription_id=subscription_id,
            amount=amount,
            currency="USD",
            status=PaymentStatus.PENDING,
            payment_method=payment_method,
            transaction_id=transaction_id,
            description=description
        )
        session.add(payment)
        await session.commit()
        await session.refresh(payment)
        return payment

    @staticmethod
    async def complete_payment(session: AsyncSession, payment_id: int) -> Payment | None:
        result = await session.execute(select(Payment).where(Payment.id == payment_id))
        payment = result.scalar_one_or_none()
        if payment:
            payment.status = PaymentStatus.COMPLETED
            await session.commit()
            await session.refresh(payment)
        return payment

    @staticmethod
    async def fail_payment(session: AsyncSession, payment_id: int) -> Payment | None:
        result = await session.execute(select(Payment).where(Payment.id == payment_id))
        payment = result.scalar_one_or_none()
        if payment:
            payment.status = PaymentStatus.FAILED
            await session.commit()
            await session.refresh(payment)
        return payment

    @staticmethod
    async def get_payment_by_id(session: AsyncSession, payment_id: int) -> Payment | None:
        result = await session.execute(select(Payment).where(Payment.id == payment_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_user_payments(session: AsyncSession, user_id: int, limit: int = 50):
        result = await session.execute(
            select(Payment).where(Payment.user_id == user_id).order_by(Payment.created_at.desc()).limit(limit)
        )
        return result.scalars().all()

