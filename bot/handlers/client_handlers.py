from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from bot.keyboards.client_kb import main_client_kb, services_kb, dates_kb, times_kb, cancel_booking_kb
from bot.database.db import async_session
from bot.database.models import Service, Booking, Client
from sqlalchemy import select
from bot.services.booking_service import get_available_dates, get_available_times, create_booking
from datetime import datetime

router = Router()

class BookingState(StatesGroup):
    choosing_service = State()
    choosing_date = State()
    choosing_time = State()
    entering_name = State()
    entering_phone = State()

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Добро пожаловать к парикмахеру Зуле! ✂️\nВыберите действие в меню ниже.",
        reply_markup=main_client_kb()
    )

@router.message(F.text == "💇 Услуги и цены")
async def show_services(message: Message):
    async with async_session() as session:
        res = await session.execute(select(Service))
        services = res.scalars().all()
        
    text = "Наши услуги:\n"
    for s in services:
        text += f"- {s.name}: {s.price} руб. ({s.duration_minutes} мин.)\n"
    await message.answer(text)

@router.message(F.text == "📞 Связаться с мастером")
async def contact_master(message: Message):
    await message.answer("Телефон для связи: +7 (999) 123-45-67\nTelegram: @zuli_hair")

@router.message(F.text == "✂️ Записаться")
async def start_booking(message: Message, state: FSMContext):
    async with async_session() as session:
        res = await session.execute(select(Service))
        services = res.scalars().all()
        
    await message.answer("Выберите услугу:", reply_markup=services_kb(services))
    await state.set_state(BookingState.choosing_service)

@router.callback_query(BookingState.choosing_service, F.data.startswith("service_sel_"))
async def service_chosen(callback: CallbackQuery, state: FSMContext):
    service_id = int(callback.data.split("_")[2])
    await state.update_data(service_id=service_id)
    
    dates = await get_available_dates()
    await callback.message.edit_text("Выберите дату:", reply_markup=dates_kb(dates))
    await state.set_state(BookingState.choosing_date)

@router.callback_query(BookingState.choosing_date, F.data.startswith("date_sel_"))
async def date_chosen(callback: CallbackQuery, state: FSMContext):
    selected_date = datetime.strptime(callback.data.split("_")[2], "%Y-%m-%d").date()
    await state.update_data(date=selected_date.strftime("%Y-%m-%d"))
    
    data = await state.get_data()
    times = await get_available_times(selected_date, data['service_id'])
    
    if not times:
        await callback.message.edit_text("К сожалению, на этот день нет свободных мест. Выберите другую дату.")
        return
        
    await callback.message.edit_text("Выберите время:", reply_markup=times_kb(times))
    await state.set_state(BookingState.choosing_time)

@router.callback_query(BookingState.choosing_time, F.data.startswith("time_sel_"))
async def time_chosen(callback: CallbackQuery, state: FSMContext):
    selected_time = callback.data.split("_")[2]
    await state.update_data(time=selected_time)
    
    # Check if we need name and phone
    async with async_session() as session:
        client_res = await session.execute(select(Client).where(Client.telegram_id == callback.from_user.id))
        client = client_res.scalars().first()
        
    if not client:
        await callback.message.edit_text("Введите ваше имя:")
        await state.set_state(BookingState.entering_name)
    else:
        await finalize_booking(callback.message, callback.from_user.id, await state.get_data(), client.name, client.phone, state)

@router.message(BookingState.entering_name)
async def name_entered(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Введите ваш номер телефона:")
    await state.set_state(BookingState.entering_phone)

@router.message(BookingState.entering_phone)
async def phone_entered(message: Message, state: FSMContext):
    data = await state.get_data()
    await finalize_booking(message, message.from_user.id, data, data['name'], message.text, state)

async def finalize_booking(message: Message, tg_id: int, data: dict, name: str, phone: str, state: FSMContext):
    s_date = datetime.strptime(data['date'], "%Y-%m-%d").date()
    s_time = datetime.strptime(data['time'], "%H:%M").time()
    
    booking_id = await create_booking(
        user_tg_id=tg_id,
        service_id=data['service_id'],
        b_date=s_date,
        b_time=s_time,
        name=name,
        phone=phone
    )
    
    await message.answer(f"✅ Запись успешно создана на {s_date.strftime('%d.%m.%Y')} {s_time.strftime('%H:%M')}!", reply_markup=main_client_kb())
    await state.clear()

@router.message(F.text == "👤 Моя запись")
async def my_bookings(message: Message):
    async with async_session() as session:
        res = await session.execute(
            select(Booking, Service)
            .join(Service)
            .join(Client)
            .where(Client.telegram_id == message.from_user.id)
            .where(Booking.date >= datetime.now().date())
        )
        bookings = res.all()
        
    if not bookings:
        await message.answer("У вас нет активных записей.")
        return
        
    for b, s in bookings:
        text = f"Запись на {b.date.strftime('%d.%m.%Y')} в {b.time.strftime('%H:%M')}\nУслуга: {s.name}"
        await message.answer(text, reply_markup=cancel_booking_kb(b.id))

@router.callback_query(F.data.startswith("cancel_cb_"))
async def cancel_booking(callback: CallbackQuery):
    booking_id = int(callback.data.split("_")[2])
    async with async_session() as session:
        b = await session.get(Booking, booking_id)
        if b:
            session.delete(b)
            await session.commit()
            await callback.message.edit_text("❌ Запись отменена.")
        else:
            await callback.answer("Запись не найдена")
