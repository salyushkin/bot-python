from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def main_admin_kb() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📅 Сегодняшние записи"), KeyboardButton(text="📋 Все записи")],
            [KeyboardButton(text="➕ Добавить запись"), KeyboardButton(text="❌ Удалить запись")],
            [KeyboardButton(text="⏰ Рабочие часы"), KeyboardButton(text="✂️ Управление услугами")]
        ],
        resize_keyboard=True
    )
    return kb
