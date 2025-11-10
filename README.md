# MineBlox Telegram Bot 2024 (pet-проект для выдуманной игры)

Telegram-бот для оформления подписки в игре MineBlox на aiogram3.

## Возможности

- 🎮 Оформление подписок (Базовая, Премиум, Ультимат)
- 💰 Система баланса и платежей
- 📊 Статистика пользователей
- 🔐 Админ панель
- 🗄️ PostgreSQL + SQLAlchemy + Alembic
- ⏰ Автоматическая проверка истёкших подписок

## Установка

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Настройте переменные окружения:
```bash
cp .env.example .env
```

Отредактируйте `.env` файл:
```
BOT_TOKEN=your_bot_token_here
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/mineblox_db
ADMIN_IDS=123456789,987654321
```

3. Создайте базу данных PostgreSQL:
```bash
createdb mineblox_db
```

4. Выполните миграции:
```bash
alembic upgrade head
```

5. Запустите бота:
```bash
python main.py
```

## Структура проекта

```
app/
├── database/        # Модели БД и настройка
├── handlers/        # Обработчики команд
├── keyboards/       # Клавиатуры
├── middlewares/     # Middleware
├── services/        # Бизнес-логика
├── schemas/         # Pydantic схемы
└── admin/           # Админ панель
alembic/             # Миграции
main.py              # Точка входа
```

## Команды бота

- `/start` - Главное меню
- `/help` - Помощь
- `/admin` - Админ панель (только для админов)
- `/add_balance <user_id> <amount>` - Пополнить баланс (админ)

## Админ функции

- Просмотр всех пользователей
- Статистика по платежам и подпискам
- Управление балансами
- Обновление данных об истёкших подписках
