import os
from dotenv import load_dotenv

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

load_dotenv()

database_url = (
    f'postgresql+psycopg://'
    f'{os.getenv('DB_USER')}:'
    f'{os.getenv('DB_PASSWORD')}@'
    f'{os.getenv('DB_HOST')}:'
    f'{os.getenv('DB_PORT')}/'
    f'{os.getenv('DB_NAME')}'
)

engine = create_async_engine(database_url)

async_session_maker = async_sessionmaker(engine, expire_on_commit=False)

async def get_session():
    async with async_session_maker() as session:
        yield session

