"""用户 ORM 模型（严格遵循 PRD 第 5.2.1 节定义）"""
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    BigInteger,
    DateTime,
    Enum,
    Index,
    Integer,
    SmallInteger,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin


class User(Base, TimestampMixin):
    """
    用户表
    - 主键：自增 BIGINT
    - 唯一键：email、username
    - 索引：status、created_at
    """

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True, comment="用户ID"
    )
    username: Mapped[str] = mapped_column(
        String(50), nullable=False, unique=True, comment="用户名"
    )
    email: Mapped[Optional[str]] = mapped_column(
        String(100), nullable=True, unique=True, comment="邮箱（可空，注册时不再强制）"
    )
    password_hash: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="密码哈希（bcrypt）"
    )
    avatar: Mapped[Optional[str]] = mapped_column(
        String(255), default=None, comment="头像URL"
    )
    phone: Mapped[Optional[str]] = mapped_column(
        String(20), default=None, comment="手机号"
    )
    status: Mapped[int] = mapped_column(
        SmallInteger,
        default=1,
        nullable=False,
        comment="状态：0-禁用，1-正常",
    )
    role: Mapped[str] = mapped_column(
        Enum("user", "admin", "superadmin", name="user_role"),
        default="user",
        nullable=False,
        comment="角色",
    )
    quota_daily: Mapped[int] = mapped_column(
        Integer, default=100000, nullable=False, comment="每日Token配额"
    )
    quota_used: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False, comment="已使用Token数"
    )
    last_login_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime, default=None, comment="最近登录时间"
    )

    # ===================== 索引 =====================
    __table_args__ = (
        Index("idx_status", "status"),
        Index("idx_created_at", "created_at"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
            "comment": "用户表",
        },
    )

    def __repr__(self) -> str:
        return f"<User id={self.id} email={self.email!r} role={self.role}>"
