from aiogram import Router, F
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.user_service import UserService
from app.services.subscription_service import SubscriptionService
from app.services.payment_service import PaymentService
from app.database.models import SubscriptionTier, PaymentStatus
from app.keyboards.main import main_keyboard

router = Router()


@router.message(F.text == "💰 Баланс")
async def show_balance(message: Message, session: AsyncSession):
    user = await UserService.get_user_by_telegram_id(session, message.from_user.id)
    if not user:
        await message.answer("Пользователь не найден")
        return

    subscription = await SubscriptionService.get_active_subscription(session, user.id)
    tier_name = "Нет подписки"
    if subscription:
        tier_names = {
            SubscriptionTier.FREE: "Бесплатная",
            SubscriptionTier.BASIC: "Базовая",
            SubscriptionTier.PREMIUM: "Премиум",
            SubscriptionTier.ULTIMATE: "Ультимат"
        }
        tier_name = tier_names.get(subscription.tier, "Неизвестная")

    text = (
        f"💰 Ваш баланс: ${float(user.balance):.2f}\n\n"
        f"🎮 Текущая подписка: {tier_name}\n\n"
        "💡 Для пополнения баланса обратитесь к администратору или используйте команду /deposit"
    )
    await message.answer(text)


@router.message(F.text == "📊 Статистика")
async def show_statistics(message: Message, session: AsyncSession):
    user = await UserService.get_user_by_telegram_id(session, message.from_user.id)
    if not user:
        await message.answer("Пользователь не найден")
        return

    subscription = await SubscriptionService.get_active_subscription(session, user.id)
    payments = await PaymentService.get_user_payments(session, user.id, limit=10)
    subscriptions_history = await SubscriptionService.get_user_subscriptions(session, user.id)

    total_spent = sum(float(p.amount) for p in payments if p.status == PaymentStatus.COMPLETED)
    active_payments = len([p for p in payments if p.status == PaymentStatus.COMPLETED])

    tier_name = "Нет подписки"
    if subscription:
        tier_names = {
            SubscriptionTier.FREE: "Бесплатная",
            SubscriptionTier.BASIC: "Базовая",
            SubscriptionTier.PREMIUM: "Премиум",
            SubscriptionTier.ULTIMATE: "Ультимат"
        }
        tier_name = tier_names.get(subscription.tier, "Неизвестная")

    text = (
        f"📊 Ваша статистика:\n\n"
        f"👤 Пользователь: {user.first_name or 'Не указано'}\n"
        f"💰 Баланс: ${float(user.balance):.2f}\n"
        f"🎮 Текущая подписка: {tier_name}\n"
        f"💳 Всего потрачено: ${total_spent:.2f}\n"
        f"📦 Активных платежей: {active_payments}\n"
        f"🔄 Всего подписок: {len(subscriptions_history)}\n"
        f"📅 Дата регистрации: {user.created_at.strftime('%d.%m.%Y')}"
    )

    await message.answer(text)

