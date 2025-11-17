import importlib
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from typing import AsyncGenerator
from app.config import settings

# === 1) 建立 Async Engine ===
async_engine = create_async_engine(
    settings.DATABASE_URL,   # 例：postgresql+psycopg://user:pwd@localhost:5432/db
    pool_size=20,
    max_overflow=10,
    echo=False,
    future=True,
)

# === 2) 建立 Async Session 工廠 ===
AsyncSessionFactory = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# === 3) 共用 Base ===
class Base(DeclarativeBase):
    pass


# === 4) 啟動時做 reset schema（create-drop）===
async def init_db(reset_schema: bool = True) -> None:
    importlib.import_module("app.pay_core.models")
    importlib.import_module("app.pay_in.models")
    importlib.import_module("app.common.models")
    """
    開發用：每次啟動時 drop_all -> create_all。
    注意：千萬別在正式環境開這個！
    """
    async with async_engine.begin() as conn:
        if reset_schema:
            # 先砍全部已知表
            await conn.run_sync(Base.metadata.drop_all)
        # 再重建
        await conn.run_sync(Base.metadata.create_all)


# === 5) FastAPI 依賴：每請求一個 Session ===
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionFactory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()