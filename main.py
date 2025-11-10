import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from app.config import settings
from app.handlers import start_router, subscription_router, profile_router, admin_router
from app.middlewares import DatabaseMiddleware, AdminMiddleware
from app.database.base import init_db
from app.services.subscription_service import SubscriptionService
from app.database.base import async_session_maker


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


async def check_expired_subscriptions():
    while True:
        try:
            async with async_session_maker() as session:
                await SubscriptionService.check_expired_subscriptions(session)
            await asyncio.sleep(3600)
        except Exception as e:
            logger.error(f"Ошибка при проверке подписок: {e}")
            await asyncio.sleep(3600)


async def main():
    logger.info("Запуск бота...")

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()

    dp.message.middleware(DatabaseMiddleware())
    dp.callback_query.middleware(DatabaseMiddleware())
    dp.message.middleware(AdminMiddleware())
    dp.callback_query.middleware(AdminMiddleware())

    dp.include_router(start_router)
    dp.include_router(subscription_router)
    dp.include_router(profile_router)
    dp.include_router(admin_router)

    await init_db()
    logger.info("База данных инициализирована")

    asyncio.create_task(check_expired_subscriptions())
    logger.info("Фоновая задача проверки подписок запущена")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

