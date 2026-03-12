from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select, and_
from bot.database.db import async_session
from bot.database.models import Booking, Client, Service
from datetime import datetime, timedelta
import logging

scheduler = AsyncIOScheduler()

async def send_reminders(bot):
    now = datetime.now()
    # Check for 24h reminders
    target_24h = now + timedelta(days=1)
    # Check for 2h reminders
    target_2h = now + timedelta(hours=2)
    
    async with async_session() as session:
        # 24 hours
        b24_res = await session.execute(
            select(Booking, Client, Service).join(Client).join(Service).where(
                and_(Booking.date == target_24h.date(), Booking.time >= (target_24h - timedelta(minutes=5)).time(), Booking.time <= (target_24h + timedelta(minutes=5)).time())
            )
        )
        for booking, client, service in b24_res.all():
            if client.telegram_id:
                try:
                    await bot.send_message(
                        client.telegram_id, 
                        f"Напоминание! Завтра в {booking.time.strftime('%H:%M')} у вас запись на {service.name}."
                    )
                except Exception as e:
                    logging.error(f"Failed to send reminder to {client.telegram_id}: {e}")

        # 2 hours
        b2_res = await session.execute(
            select(Booking, Client, Service).join(Client).join(Service).where(
                and_(Booking.date == target_2h.date(), Booking.time >= (target_2h - timedelta(minutes=5)).time(), Booking.time <= (target_2h + timedelta(minutes=5)).time())
            )
        )
        for booking, client, service in b2_res.all():
            if client.telegram_id:
                try:
                    await bot.send_message(
                        client.telegram_id, 
                        f"Напоминание! Через 2 часа в {booking.time.strftime('%H:%M')} у вас запись на {service.name}."
                    )
                except Exception as e:
                    logging.error(f"Failed to send reminder to {client.telegram_id}: {e}")

def setup_scheduler(bot):
    scheduler.add_job(send_reminders, 'interval', minutes=10, args=[bot])
    scheduler.start()
