"""SQLAlchemy 2.0 异步数据库会话管理"""
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import AsyncAdaptedQueuePool

from app.core.config import settings


# ===================== 引擎（单例） =====================
# 优点：连接池复用，避免每次请求都新建连接
engine = create_async_engine(
    settings.async_database_url,
    echo=settings.MYSQL_ECHO,
    pool_size=settings.MYSQL_POOL_SIZE,
    max_overflow=settings.MYSQL_MAX_OVERFLOW,
    pool_recycle=settings.MYSQL_POOL_RECYCLE,
    pool_pre_ping=True,                # 自动剔除死连接
    poolclass=AsyncAdaptedQueuePool,   # 异步队列连接池
    future=True,
)

# 会话工厂
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,            # commit 后不强制重新查询
    autoflush=False,                   # 手动控制 flush 节奏
)


# ===================== FastAPI 依赖 =====================
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    依赖注入：每个请求获取独立 Session
    - 自动 commit（无异常时）
    - 自动 rollback（异常时）
    - 自动 close
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
