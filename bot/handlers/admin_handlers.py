from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from bot.keyboards.admin_kb import main_admin_kb
from bot.config import ADMIN_ID
from bot.database.db import async_session
from bot.database.models import Booking, Client, Service
from sqlalchemy import select
from datetime import date

router = Router()

# Security check middleware or filter can be added, simple check here
def is_admin(msg: Message):
    return msg.from_user.id == ADMIN_ID

@router.message(Command("admin"))
async def admin_start(message: Message):
    if not is_admin(message):
        return
    await message.answer("Панель администратора:", reply_markup=main_admin_kb())

@router.message(F.text == "📅 Сегодняшние записи")
async def today_bookings(message: Message):
    if not is_admin(message):
        return
        
    today = date.today()
    async with async_session() as session:
        res = await session.execute(
            select(Booking, Client, Service)
            .join(Client)
            .join(Service)
            .where(Booking.date == today)
            .order_by(Booking.time)
        )
        bookings = res.all()
        
    if not bookings:
        await message.answer("Сегодня нет записей.")
        return
        
    text = f"Записи на сегодня ({today.strftime('%d.%m.%Y')}):\n\n"
    for b, c, s in bookings:
        text += f"{b.time.strftime('%H:%M')} — {c.name} — {s.name}\n"
        
    await message.answer(text)

# Note: Further states for manual adding logic can be similarly implemented like in client_handlers using FSM.
# They are omitted here to keep the file concise, but follow the same pattern (choosing service, date, time, but for a manual client entry).
