import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone, timedelta
from uuid import uuid4
from app.services.user_service import UserService
from app.services.subscription_service import SubscriptionService
from app.database.models import SubscriptionTier, PaymentStatus, Payment, Subscription
from app.keyboards.main import main_keyboard, subscription_keyboard
from app.keyboards.subscription import subscription_tier_keyboard, confirm_keyboard
from decimal import Decimal

router = Router()
logger = logging.getLogger(__name__)


class SubscriptionStates(StatesGroup):
    waiting_confirmation = State()


@router.message(F.text == "💎 Подписки")
async def show_subscriptions(message: Message):
    text = (
        "💎 Выберите подписку:\n\n"
        "📦 Базовая - $9.99/мес\n"
        "• Доступ к базовым серверам\n"
        "• До 10 игроков на сервере\n"
        "• Базовая поддержка\n\n"
        "⭐ Премиум - $19.99/мес\n"
        "• Доступ ко всем серверам\n"
        "• До 50 игроков на сервере\n"
        "• Приоритетная поддержка\n"
        "• Эксклюзивные скины\n\n"
        "👑 Ультимат - $39.99/мес\n"
        "• Все возможности Премиум\n"
        "• До 100 игроков на сервере\n"
        "• Персональный сервер\n"
        "• VIP поддержка 24/7\n"
        "• Эксклюзивный контент"
    )
    await message.answer(text, reply_markup=subscription_keyboard())


@router.callback_query(F.data.startswith("sub_"))
async def select_subscription(callback: CallbackQuery, session: AsyncSession, state: FSMContext):
    tier_map = {
        "sub_basic": SubscriptionTier.BASIC,
        "sub_premium": SubscriptionTier.PREMIUM,
        "sub_ultimate": SubscriptionTier.ULTIMATE
    }

    tier = tier_map.get(callback.data)
    if not tier:
        await callback.answer("Неизвестная подписка", show_alert=True)
        return

    tier_str = callback.data.replace("sub_", "")

    user = await UserService.get_user_by_telegram_id(session, callback.from_user.id)
    if not user:
        await callback.answer("Пользователь не найден", show_alert=True)
        return

    price = SubscriptionService.get_tier_price(tier)
    tier_names = {
        SubscriptionTier.BASIC: "Базовая",
        SubscriptionTier.PREMIUM: "Премиум",
        SubscriptionTier.ULTIMATE: "Ультимат"
    }

    text = (
        f"📦 Подписка: {tier_names[tier]}\n"
        f"💰 Стоимость: ${price}/месяц\n"
        f"💳 Ваш баланс: ${float(user.balance):.2f}\n\n"
    )

    if float(user.balance) >= price:
        text += "✅ У вас достаточно средств для оформления подписки."
        await state.update_data(tier=tier.value, price=price)
        await state.set_state(SubscriptionStates.waiting_confirmation)
        await callback.message.edit_text(text, reply_markup=subscription_tier_keyboard(tier_str))
    else:
        text += f"❌ Недостаточно средств. Нужно пополнить баланс на ${price - float(user.balance):.2f}"
        await callback.message.edit_text(text)
        await callback.answer()

    await callback.answer()


@router.callback_query(F.data.startswith("confirm_"))
async def confirm_subscription(callback: CallbackQuery, session: AsyncSession, state: FSMContext):
    data = await state.get_data()
    tier_value = data.get("tier")
    price = data.get("price")

    if not tier_value or not price:
        await callback.answer("Ошибка данных", show_alert=True)
        return

    user = await UserService.get_user_by_telegram_id(session, callback.from_user.id)
    if not user:
        await callback.answer("Пользователь не найден", show_alert=True)
        return

    tier = SubscriptionTier(tier_value)

    if float(user.balance) < price:
        await callback.answer("Недостаточно средств на балансе", show_alert=True)
        return

    try:
        user.balance -= Decimal(str(price))
        
        existing = await SubscriptionService.get_active_subscription(session, user.id)
        if existing:
            existing.is_active = False

        duration_days = SubscriptionService.TIER_DURATION_DAYS.get(tier)
        end_date = datetime.now(timezone.utc) + timedelta(days=duration_days) if duration_days else None

        subscription = Subscription(
            user_id=user.id,
            tier=tier,
            end_date=end_date,
            is_active=True
        )
        session.add(subscription)
        await session.flush()
        
        payment = Payment(
            user_id=user.id,
            subscription_id=subscription.id,
            amount=Decimal(str(price)),
            currency="USD",
            status=PaymentStatus.COMPLETED,
            payment_method="balance",
            transaction_id=str(uuid4()),
            description=f"Подписка {tier.value}"
        )
        session.add(payment)
        
        await session.commit()
        await session.refresh(subscription)
    except Exception as e:
        await session.rollback()
        logger.error(f"Ошибка при оформлении подписки: {e}")
        await callback.answer("Ошибка при оформлении подписки", show_alert=True)
        return

    tier_names = {
        SubscriptionTier.BASIC: "Базовая",
        SubscriptionTier.PREMIUM: "Премиум",
        SubscriptionTier.ULTIMATE: "Ультимат"
    }

    end_date_str = subscription.end_date.strftime("%d.%m.%Y") if subscription.end_date else "Бессрочно"

    text = (
        f"✅ Подписка успешно оформлена!\n\n"
        f"📦 Подписка: {tier_names[tier]}\n"
        f"📅 Действует до: {end_date_str}\n"
        f"💳 Списанно: ${price:.2f}\n"
        f"💰 Остаток на балансе: ${float(user.balance):.2f}\n\n"
        f"🎮 Теперь вы можете пользоваться всеми преимуществами подписки!"
    )

    await callback.message.edit_text(text)
    await callback.answer("Подписка оформлена!", show_alert=True)
    await state.clear()


@router.callback_query(F.data == "cancel_sub")
async def cancel_subscription(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Оформление подписки отменено")
    await callback.answer()


@router.callback_query(F.data == "back_main")
async def back_main(callback: CallbackQuery):
    await callback.message.delete()
    await callback.answer()


@router.message(F.text == "🎮 Моя подписка")
async def my_subscription(message: Message, session: AsyncSession):
    user = await UserService.get_user_by_telegram_id(session, message.from_user.id)
    if not user:
        await message.answer("Пользователь не найден")
        return

    subscription = await SubscriptionService.get_active_subscription(session, user.id)

    if not subscription or not subscription.is_active:
        text = (
            "❌ У вас нет активной подписки\n\n"
            "💎 Оформите подписку, чтобы получить доступ ко всем функциям игры!"
        )
        await message.answer(text, reply_markup=subscription_keyboard())
        return

    tier_names = {
        SubscriptionTier.FREE: "Бесплатная",
        SubscriptionTier.BASIC: "Базовая",
        SubscriptionTier.PREMIUM: "Премиум",
        SubscriptionTier.ULTIMATE: "Ультимат"
    }

    end_date_str = subscription.end_date.strftime("%d.%m.%Y %H:%M") if subscription.end_date else "Бессрочно"
    days_left = (subscription.end_date - datetime.now(timezone.utc)).days if subscription.end_date else None

    text = (
        f"🎮 Ваша подписка:\n\n"
        f"📦 Тип: {tier_names[subscription.tier]}\n"
        f"📅 Действует до: {end_date_str}\n"
    )

    if days_left is not None:
        if days_left > 0:
            text += f"⏰ Осталось дней: {days_left}\n"
        else:
            text += "⏰ Подписка истекла\n"

    text += f"🔄 Автопродление: {'Да' if subscription.auto_renew else 'Нет'}\n"

    if subscription.tier == SubscriptionTier.FREE:
        text += "\n💎 Оформите платную подписку для расширенных возможностей!"

    await message.answer(text)

