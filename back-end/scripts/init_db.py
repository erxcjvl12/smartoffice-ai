"""
数据库初始化脚本
- 创建所有表（基于 ORM 模型）
- 幂等：已存在的表不会重建
用法：python scripts/init_db.py
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到 PYTHONPATH
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from loguru import logger
from sqlalchemy import text

from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
# 显式导入所有模型以触发 metadata 注册
from app.models.user import User  # noqa: F401
from app.models.email_verification import EmailVerification  # noqa: F401
from app.models.document import Document  # noqa: F401


async def create_database_if_not_exists() -> None:
    """若目标数据库不存在则创建（连接到 server 级）"""
    import asyncmy

    conn = await asyncmy.connect(
        host=settings.MYSQL_HOST,
        port=settings.MYSQL_PORT,
        user=settings.MYSQL_USER,
        password=settings.MYSQL_PASSWORD,
        charset=settings.MYSQL_CHARSET,
    )
    try:
        async with conn.cursor() as cur:
            await cur.execute(
                f"CREATE DATABASE IF NOT EXISTS `{settings.MYSQL_DATABASE}` "
                f"DEFAULT CHARACTER SET {settings.MYSQL_CHARSET} "
                f"COLLATE utf8mb4_unicode_ci"
            )
        logger.info(f"✅ 数据库 `{settings.MYSQL_DATABASE}` 已就绪")
    finally:
        await conn.ensure_closed()


async def create_tables() -> None:
    """创建所有表（幂等）"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info(f"✅ 表结构已创建（{len(Base.metadata.tables)} 张表）")


async def migrate_email_to_nullable() -> None:
    """
    迁移：把 users.email 改为可空（保留唯一约束）
    - 旧数据保持不变
    - 新注册时不再强制 email
    - 幂等：再次执行不会报错
    """
    async with engine.begin() as conn:
        # 检查 email 字段当前定义
        result = await conn.execute(
            text(
                "SELECT IS_NULLABLE FROM information_schema.COLUMNS "
                "WHERE TABLE_SCHEMA = :db AND TABLE_NAME = 'users' AND COLUMN_NAME = 'email'"
            ),
            {"db": settings.MYSQL_DATABASE},
        )
        row = result.fetchone()
        if not row:
            logger.warning("⚠️ users.email 列不存在，跳过迁移")
            return
        if row[0] == "YES":
            logger.info("✅ users.email 已为可空，无需迁移")
            return

        # 修改列定义：去掉 NOT NULL，保留 UNIQUE 约束
        await conn.execute(
            text("ALTER TABLE users MODIFY COLUMN email VARCHAR(100) NULL UNIQUE COMMENT '邮箱（可空）'")
        )
        logger.success("✅ users.email 已迁移为可空（保留唯一约束）")


async def main() -> None:
    logger.info(f"🚀 初始化数据库：{settings.MYSQL_HOST}:{settings.MYSQL_PORT}")
    try:
        await create_database_if_not_exists()
        await create_tables()
        await migrate_email_to_nullable()
        logger.success("🎉 数据库初始化完成！")
    except Exception as e:
        logger.error(f"❌ 初始化失败：{e}")
        sys.exit(1)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
