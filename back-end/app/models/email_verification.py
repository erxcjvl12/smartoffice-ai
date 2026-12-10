"""
邮箱验证码 ORM 模型

字段说明：
- id          主键
- email       目标邮箱（小写）
- code        6 位数字验证码（bcrypt 哈希后存储）
- purpose     用途：register / login / reset_password / change_email
- expires_at  过期时间
- used        是否已使用（消费后置为 True）
- attempts    校验失败次数（防暴力破解，超过上限自动失效）
- ip_address  发起请求的 IP（审计/限流）
- created_at  创建时间
"""
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    DateTime,
    Index,
    Integer,
    SmallInteger,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class EmailVerification(Base):
    """
    邮箱验证码记录表
    - 一个邮箱可以有多个未过期的验证码（最新一条有效）
    - 使用后标记 used=1，避免重复消费
    - 定期清理过期记录（建议通过定时任务或数据库事件）
    """

    __tablename__ = "email_verifications"

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True, comment="主键ID"
    )
    email: Mapped[str] = mapped_column(
        String(100), nullable=False, index=True, comment="目标邮箱"
    )
    code_hash: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="验证码哈希（bcrypt）"
    )
    purpose: Mapped[str] = mapped_column(
        String(32), nullable=False, default="register", comment="用途"
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, comment="过期时间"
    )
    used: Mapped[int] = mapped_column(
        SmallInteger, default=0, nullable=False, comment="是否已使用：0-否，1-是"
    )
    attempts: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False, comment="校验失败次数"
    )
    ip_address: Mapped[str | None] = mapped_column(
        String(45), default=None, comment="发起请求的 IP"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False, comment="创建时间"
    )

    # ===================== 索引 =====================
    # 复合索引：邮箱 + 用途 + 创建时间（按时间倒序取最新一条）
    __table_args__ = (
        Index("idx_email_purpose_created", "email", "purpose", "created_at"),
        Index("idx_expires_at", "expires_at"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
            "comment": "邮箱验证码记录表",
        },
    )

    def __repr__(self) -> str:
        return (
            f"<EmailVerification id={self.id} email={self.email!r} "
            f"purpose={self.purpose} used={self.used}>"
        )

    @property
    def is_expired(self) -> bool:
        """是否已过期"""
        return datetime.utcnow() >= self.expires_at

    @property
    def is_active(self) -> bool:
        """是否仍可用（未使用 + 未过期 + 未超出尝试次数）"""
        return self.used == 0 and not self.is_expired and self.attempts < 5
