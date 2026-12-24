import os

from sqlalchemy import text, select

from app.models import User

async def test_database_connection(test_engine):
    async with test_engine.connect() as connection:
        result = await connection.execute(text("SELECT current_database()"))

        assert result.scalar_one() == os.environ['TEST_DB_NAME']

async def test_database_transaction(test_session):
    user = User(name="Transaction Test User", email="transaction.test@example.com")

    test_session.add(user)

    await test_session.commit()
    await test_session.refresh(user)

    result = await test_session.scalar(select(User).where(User.email == user.email))

    assert result is not None
    assert result.id == user.id