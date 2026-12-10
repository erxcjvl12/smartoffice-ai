"""
用户文档元数据 ORM 模型
- 保存用户上传过的文件信息
- 关联 Kimi file_id 用于拉取解析内容
- 缓存解析后的纯文本，避免每次对话都重新拉取
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    BigInteger,
    DateTime,
    Index,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin


class Document(Base, TimestampMixin):
    """
    文档表
    - 主键：自增 BIGINT
    - user_id + kimi_file_id 联合唯一（同一文件不能重复入库）
    - extracted_text：缓存 Kimi 解析结果，避免重复拉取
    """

    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True, comment="文档ID"
    )
    user_id: Mapped[int] = mapped_column(
        BigInteger, nullable=False, index=True, comment="所属用户ID"
    )
    kimi_file_id: Mapped[str] = mapped_column(
        String(128), nullable=False, comment="Kimi 返回的文件唯一标识"
    )
    filename: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="原始文件名"
    )
    file_ext: Mapped[str] = mapped_column(
        String(16), nullable=False, default="", comment="扩展名（小写，无点）"
    )
    file_type: Mapped[str] = mapped_column(
        String(32), nullable=False, default="", comment="语义类型：pdf/doc/xls/..."
    )
    file_size: Mapped[int] = mapped_column(
        BigInteger, default=0, nullable=False, comment="字节数"
    )
    purpose: Mapped[str] = mapped_column(
        String(32), default="file-extract", nullable=False, comment="Kimi purpose"
    )
    status: Mapped[str] = mapped_column(
        String(16), default="processing", nullable=False,
        comment="状态：processing / ready / failed",
    )
    error_message: Mapped[Optional[str]] = mapped_column(
        Text, default=None, comment="解析失败原因"
    )
    extracted_text: Mapped[Optional[str]] = mapped_column(
        Text, default=None, comment="Kimi 解析后的纯文本（缓存）"
    )
    extracted_chars: Mapped[int] = mapped_column(
        BigInteger, default=0, nullable=False, comment="提取字符数"
    )

    # ===================== 索引 =====================
    __table_args__ = (
        Index("uk_user_kimi_file", "user_id", "kimi_file_id", unique=True),
        Index("idx_user_created", "user_id", "created_at"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
            "comment": "用户文档表（Kimi 解析）",
        },
    )

    def __repr__(self) -> str:
        return f"<Document id={self.id} user_id={self.user_id} filename={self.filename!r} status={self.status}>"
