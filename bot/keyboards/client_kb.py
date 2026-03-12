from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def main_client_kb() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="✂️ Записаться")],
            [KeyboardButton(text="💇 Услуги и цены"), KeyboardButton(text="👤 Моя запись")],
            [KeyboardButton(text="📞 Связаться с мастером")]
        ],
        resize_keyboard=True
    )
    return kb

def cancel_booking_kb(booking_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="❌ Отменить запись", callback_data=f"cancel_cb_{booking_id}")
    return builder.as_markup()

def services_kb(services: list) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for s in services:
        builder.button(text=f"{s.name} - {s.price}₽", callback_data=f"service_sel_{s.id}")
    builder.adjust(1)
    return builder.as_markup()

def dates_kb(dates: list, page: int = 0) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for d in dates:
        builder.button(text=d.strftime("%d.%m.%Y"), callback_data=f"date_sel_{d.strftime('%Y-%m-%d')}")
    builder.adjust(2)
    return builder.as_markup()

def times_kb(times: list) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for t in times:
        builder.button(text=t.strftime("%H:%M"), callback_data=f"time_sel_{t.strftime('%H:%M')}")
    builder.adjust(3)
    return builder.as_markup()
