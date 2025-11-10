from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.user_service import UserService
from app.services.subscription_service import SubscriptionService
from app.services.payment_service import PaymentService
from app.database.models import SubscriptionTier, PaymentStatus
from app.keyboards.main import admin_keyboard, main_keyboard
from app.config import settings

router = Router()


@router.message(Command("admin"))
async def admin_panel(message: Message, is_admin: bool):
    if not is_admin:
        await message.answer("❌ У вас нет доступа к админ панели")
        return

    await message.answer("🔐 Админ панель", reply_markup=admin_keyboard())


@router.message(F.text == "👥 Пользователи")
async def admin_users(message: Message, session: AsyncSession, is_admin: bool):
    if not is_admin:
        return

    users = await UserService.get_all_users(session, limit=50)
    total_users = len(users)
    active_subscriptions = 0

    for user in users:
        sub = await SubscriptionService.get_active_subscription(session, user.id)
        if sub and sub.is_active:
            active_subscriptions += 1

    text = (
        f"👥 Статистика пользователей:\n\n"
        f"📊 Всего пользователей: {total_users}\n"
        f"✅ Активных подписок: {active_subscriptions}\n"
        f"💰 Общий баланс: ${sum(float(u.balance) for u in users):.2f}\n\n"
        f"📋 Последние 10 пользователей:\n"
    )

    for user in users[:10]:
        text += f"• {user.first_name or 'Не указано'} (@{user.username or 'нет'}) - ${float(user.balance):.2f}\n"

    await message.answer(text)


@router.message(F.text == "📊 Статистика")
async def admin_statistics(message: Message, session: AsyncSession, is_admin: bool):
    if not is_admin:
        return

    users = await UserService.get_all_users(session, limit=1000)
    all_payments = []

    for user in users:
        payments = await PaymentService.get_user_payments(session, user.id, limit=100)
        all_payments.extend(payments)

    total_revenue = sum(float(p.amount) for p in all_payments if p.status == PaymentStatus.COMPLETED)
    pending_payments = len([p for p in all_payments if p.status == PaymentStatus.PENDING])
    completed_payments = len([p for p in all_payments if p.status == PaymentStatus.COMPLETED])

    subscriptions_by_tier = {
        SubscriptionTier.FREE: 0,
        SubscriptionTier.BASIC: 0,
        SubscriptionTier.PREMIUM: 0,
        SubscriptionTier.ULTIMATE: 0
    }

    for user in users:
        sub = await SubscriptionService.get_active_subscription(session, user.id)
        if sub and sub.is_active:
            subscriptions_by_tier[sub.tier] = subscriptions_by_tier.get(sub.tier, 0) + 1

    text = (
        f"📊 Общая статистика:\n\n"
        f"👥 Всего пользователей: {len(users)}\n"
        f"💰 Общая выручка: ${total_revenue:.2f}\n"
        f"💳 Всего платежей: {len(all_payments)}\n"
        f"✅ Завершённых: {completed_payments}\n"
        f"⏳ Ожидающих: {pending_payments}\n\n"
        f"🎮 Подписки по типам:\n"
        f"📦 Базовая: {subscriptions_by_tier[SubscriptionTier.BASIC]}\n"
        f"⭐ Премиум: {subscriptions_by_tier[SubscriptionTier.PREMIUM]}\n"
        f"👑 Ультимат: {subscriptions_by_tier[SubscriptionTier.ULTIMATE]}\n"
        f"🆓 Бесплатная: {subscriptions_by_tier[SubscriptionTier.FREE]}"
    )

    await message.answer(text)


@router.message(F.text == "💰 Платежи")
async def admin_payments(message: Message, session: AsyncSession, is_admin: bool):
    if not is_admin:
        return

    users = await UserService.get_all_users(session, limit=100)
    recent_payments = []

    for user in users:
        payments = await PaymentService.get_user_payments(session, user.id, limit=10)
        recent_payments.extend(payments)

    recent_payments.sort(key=lambda x: x.created_at, reverse=True)
    recent_payments = recent_payments[:20]

    text = "💰 Последние платежи:\n\n"

    if not recent_payments:
        text += "Нет платежей"
    else:
        for payment in recent_payments:
            status_emoji = {
                PaymentStatus.COMPLETED: "✅",
                PaymentStatus.PENDING: "⏳",
                PaymentStatus.FAILED: "❌",
                PaymentStatus.REFUNDED: "🔄"
            }
            emoji = status_emoji.get(payment.status, "❓")
            text += (
                f"{emoji} ${float(payment.amount):.2f} - "
                f"{payment.status.value} - "
                f"{payment.created_at.strftime('%d.%m.%Y %H:%M')}\n"
            )

    await message.answer(text)


@router.message(F.text == "🔄 Обновить данные")
async def admin_refresh(message: Message, session: AsyncSession, is_admin: bool):
    if not is_admin:
        return

    await SubscriptionService.check_expired_subscriptions(session)
    await message.answer("✅ Данные обновлены. Истёкшие подписки деактивированы.")


@router.message(Command("add_balance"))
async def admin_add_balance(message: Message, session: AsyncSession, is_admin: bool):
    if not is_admin:
        await message.answer("❌ У вас нет доступа")
        return

    parts = message.text.split()
    if len(parts) < 3:
        await message.answer("Использование: /add_balance <user_id> <amount>")
        return

    try:
        user_id = int(parts[1])
        amount = float(parts[2])
    except ValueError:
        await message.answer("❌ Неверный формат. Используйте: /add_balance <user_id> <amount>")
        return

    user = await UserService.get_user_by_id(session, user_id)
    if not user:
        await message.answer(f"❌ Пользователь с ID {user_id} не найден")
        return

    await UserService.update_user_balance(session, user.id, amount)
    await message.answer(f"✅ Баланс пользователя {user.first_name or 'Не указано'} пополнен на ${amount:.2f}")

