from datetime import date, time, datetime, timedelta
from sqlalchemy import select, and_
from bot.database.models import Booking, Settings, Service, Client
from bot.database.db import async_session

async def get_available_dates() -> list[date]:
    # Placeholder: return next 7 days
    today = date.today()
    return [today + timedelta(days=i) for i in range(7)]

async def get_available_times(target_date: date, service_id: int) -> list[time]:
    async with async_session() as session:
        # Get settings
        set_res = await session.execute(select(Settings))
        settings = set_res.scalars().first()
        if not settings:
            return []
            
        # Get service duration
        srv_res = await session.execute(select(Service).where(Service.id == service_id))
        service = srv_res.scalars().first()
        if not service:
            return []
            
        duration = service.duration_minutes
        
        # Get existing bookings for the day
        b_res = await session.execute(
            select(Booking, Service)
            .join(Service)
            .where(Booking.date == target_date)
        )
        existing_bookings = b_res.all()
        
        # Generate all slots based on settings
        slots = []
        current_dt = datetime.combine(target_date, settings.work_start)
        end_dt = datetime.combine(target_date, settings.work_end)
        
        while current_dt + timedelta(minutes=duration) <= end_dt:
            # Check if this slot overlaps with existing bookings
            slot_end = current_dt + timedelta(minutes=duration)
            overlap = False
            for booking, b_service in existing_bookings:
                b_start = datetime.combine(target_date, booking.time)
                b_end = b_start + timedelta(minutes=b_service.duration_minutes)
                
                if current_dt < b_end and slot_end > b_start:
                    overlap = True
                    break
                    
            if not overlap and (target_date != date.today() or current_dt.time() > datetime.now().time()):
                slots.append(current_dt.time())
                
            current_dt += timedelta(minutes=settings.slot_duration)
            
        return slots

async def create_booking(user_tg_id: int, service_id: int, b_date: date, b_time: time, name: str = None, phone: str = None, is_admin: bool = False):
    async with async_session() as session:
        # Find or create client
        client_res = await session.execute(select(Client).where(Client.telegram_id == user_tg_id))
        client = client_res.scalars().first()
        
        if not client:
            client = Client(telegram_id=user_tg_id, name=name or "Unknown", phone=phone or "Unknown")
            session.add(client)
            await session.flush()
            
        booking = Booking(
            client_id=client.id,
            service_id=service_id,
            date=b_date,
            time=b_time,
            created_by_admin=is_admin
        )
        session.add(booking)
        await session.commit()
        return booking.id
