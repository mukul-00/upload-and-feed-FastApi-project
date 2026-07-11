# db.py handles the database connection and database sessions.

from collections.abc import AsyncGenerator

from fastapi import Depends

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
    async_sessionmaker
)

from sqlalchemy.orm import DeclarativeBase

from fastapi_users.db import SQLAlchemyUserDatabase


DATABASE_URL = "sqlite+aiosqlite:///./test.db"

# sqlite      -> Database type
# aiosqlite   -> Async SQLite driver
# ./test.db   -> Database file


# Parent class for all database models.
# User and Post will inherit from this Base class.
class Base(DeclarativeBase):
    pass


# Creates the connection engine for the database.
engine = create_async_engine(DATABASE_URL)


# Flow:
#
# FastAPI
#    ↓
# Engine
#    ↓
# SQLite Database


# Factory that creates database sessions.
async_session_maker = async_sessionmaker(
    engine,
    expire_on_commit=False
)

# expire_on_commit=False keeps already loaded object data
# available after session.commit().


# Creates database tables when the application starts.
async def create_db_and_table():

    # Import models so SQLAlchemy knows about them
    # before create_all() runs.
    from app import models

    async with engine.begin() as conn:

        # Base.metadata contains information about
        # all models that inherit from Base.
        await conn.run_sync(Base.metadata.create_all)


# Provides one database session for a request.
async def get_async_session() -> AsyncGenerator[AsyncSession, None]:

    async with async_session_maker() as session:

        yield session


# Flow:
#
# Request arrives
#       ↓
# Create session
#       ↓
# Give session to route
#       ↓
# Route uses database
#       ↓
# Request finishes
#       ↓
# Session closes automatically


# Provides the User database adapter to FastAPI Users.
async def get_user_db(
    session: AsyncSession = Depends(get_async_session)
):

    # Import here to avoid circular imports.
    from app.models import User

    yield SQLAlchemyUserDatabase(
        session,
        User
    )


# Flow:
#
# get_async_session()
#       ↓
# AsyncSession
#       ↓
# get_user_db()
#       ↓
# SQLAlchemyUserDatabase
#       ↓
# FastAPI Users can access User table