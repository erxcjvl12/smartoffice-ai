"""pytest 全局 fixture"""
import asyncio
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings
from app.db.base import Base
from app.main import app


# ===================== 事件循环 =====================
@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


# ===================== 测试数据库 =====================
TEST_DATABASE_URL = settings.async_database_url + "_test"


@pytest_asyncio.fixture(scope="session")
async def test_engine():
    """测试用引擎：使用独立数据库 _test"""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False, future=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """每个测试一个事务回滚的 session"""
    Session = async_sessionmaker(bind=test_engine, expire_on_commit=False, autoflush=False)
    async with Session() as session:
        yield session
        await session.rollback()


# ===================== HTTP 客户端 =====================
@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    """注入 FastAPI 应用"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
