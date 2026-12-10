"""Regression: asyncmy pool checks must work with modern PyMySQL installed."""
from types import SimpleNamespace
from unittest.mock import AsyncMock

from sqlalchemy.dialects.mysql.asyncmy import (
    AsyncAdapt_asyncmy_connection,
    MySQLDialect_asyncmy,
)
from sqlalchemy.util.concurrency import greenlet_spawn


async def test_asyncmy_pool_ping_disables_reconnect():
    driver_connection = SimpleNamespace(ping=AsyncMock(return_value=None))
    connection = AsyncAdapt_asyncmy_connection(
        MySQLDialect_asyncmy.import_dbapi(), driver_connection
    )
    assert await greenlet_spawn(MySQLDialect_asyncmy().do_ping, connection) is True
    driver_connection.ping.assert_awaited_once_with(reconnect=False)
