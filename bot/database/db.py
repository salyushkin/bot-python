from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from bot.config import DATABASE_URL
from bot.database.models import Base, Settings
from sqlalchemy import select
from datetime import time

engine = create_async_engine(DATABASE_URL, echo=False)
async_session = async_sessionmaker(engine, expire_on_commit=False)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Init default settings
    async with async_session() as session:
        result = await session.execute(select(Settings))
        settings = result.scalars().first()
        if not settings:
            default_settings = Settings(
                work_start=time(10, 0),
                work_end=time(19, 0),
                slot_duration=30
            )
            session.add(default_settings)
            
            # Setup default test services
            from bot.database.models import Service
            session.add_all([
                Service(name="Женская стрижка", price=1500, duration_minutes=60),
                Service(name="Мужская стрижка", price=1000, duration_minutes=30),
            ])
            
            await session.commit()
