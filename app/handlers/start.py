from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart, Command
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.user_service import UserService
from app.keyboards.main import main_keyboard, admin_keyboard
from app.config import settings

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, session: AsyncSession):
    user = await UserService.get_or_create_user(
        session=session,
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name
    )

    welcome_text = (
        f"👋 Привет, {message.from_user.first_name}!\n\n"
        "Добро пожаловать в MineBlox - лучшую игру для творчества!\n\n"
        "🎮 С нашим ботом ты можешь:\n"
        "• Оформить подписку на игру\n"
        "• Управлять своим балансом\n"
        "• Получать доступ к премиум серверам\n"
        "• Наслаждаться эксклюзивными функциями\n\n"
        "Выберите действие из меню:"
    )

    if user.telegram_id in settings.admin_ids_list:
        await message.answer(welcome_text, reply_markup=admin_keyboard())
    else:
        await message.answer(welcome_text, reply_markup=main_keyboard())


@router.message(Command("help"))
async def cmd_help(message: Message):
    help_text = (
        "ℹ️ Помощь по боту MineBlox\n\n"
        "📋 Доступные команды:\n"
        "/start - Главное меню\n"
        "/help - Помощь\n\n"
        "🎮 Функции:\n"
        "• Моя подписка - посмотреть текущую подписку\n"
        "• Подписки - выбрать и оформить подписку\n"
        "• Баланс - посмотреть баланс и пополнить\n"
        "• Статистика - ваша статистика в игре\n\n"
        "💡 Подписки:\n"
        "📦 Базовая - доступ к базовым серверам\n"
        "⭐ Премиум - доступ ко всем серверам + бонусы\n"
        "👑 Ультимат - все возможности + приоритетная поддержка\n\n"
        "❓ Если у вас есть вопросы, напишите администратору"
    )
    await message.answer(help_text)


@router.message(F.text == "ℹ️ Помощь")
async def help_button(message: Message):
    await cmd_help(message)


@router.message(F.text == "🔙 Главное меню")
async def back_to_main(message: Message, session: AsyncSession, is_admin: bool):
    if is_admin:
        await message.answer("Главное меню", reply_markup=admin_keyboard())
    else:
        await message.answer("Главное меню", reply_markup=main_keyboard())

