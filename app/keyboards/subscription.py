from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def subscription_tier_keyboard(tier: str) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Подтвердить", callback_data=f"confirm_{tier}")],
            [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_sub")]
        ]
    )
    return keyboard


def confirm_keyboard() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Да", callback_data="yes_pay")],
            [InlineKeyboardButton(text="❌ Нет", callback_data="no_pay")]
        ]
    )
    return keyboard

