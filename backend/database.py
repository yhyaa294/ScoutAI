from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
import os
from dotenv import load_dotenv

load_dotenv()

# Use a robust default for development, but enforce env var in production
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./scoutai.db")

# Configure engine args based on DB type
engine_args = {
    "echo": False,
    "pool_pre_ping": True,
}

if "sqlite" in DATABASE_URL:
    # SQLite specific settings
    engine_args["connect_args"] = {"check_same_thread": False}
else:
    # PostgreSQL specific settings
    engine_args["pool_size"] = 20
    engine_args["max_overflow"] = 10

# Create Async Engine with connection pooling settings
engine = create_async_engine(
    DATABASE_URL,
    **engine_args
)

# Create Async Session Factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False
)

Base = declarative_base()

async def get_db():
    """
    Dependency for FastAPI to get DB session.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
