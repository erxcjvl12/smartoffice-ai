"""
文档相关 Pydantic Schemas
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ===================== 响应模型 =====================

class DocumentInfo(BaseModel):
    """文档元数据（用于列表 / 单条返回）"""
    id: int = Field(..., description="文档ID")
    kimi_file_id: str = Field(..., description="Kimi 文件ID")
    filename: str = Field(..., description="原始文件名")
    file_ext: str = Field(..., description="扩展名（小写）")
    file_type: str = Field(..., description="语义类型（pdf/doc/...）")
    file_size: int = Field(..., description="字节数")
    status: str = Field(..., description="状态：processing/ready/failed")
    error_message: Optional[str] = Field(default=None, description="失败原因")
    extracted_chars: int = Field(..., description="已解析字符数")
    created_at: str = Field(..., description="创建时间 ISO8601")
    updated_at: str = Field(..., description="更新时间 ISO8601")

    @classmethod
    def from_orm_obj(cls, doc) -> "DocumentInfo":
        return cls(
            id=doc.id,
            kimi_file_id=doc.kimi_file_id,
            filename=doc.filename,
            file_ext=doc.file_ext or "",
            file_type=doc.file_type or "",
            file_size=doc.file_size or 0,
            status=doc.status or "processing",
            error_message=doc.error_message,
            extracted_chars=doc.extracted_chars or 0,
            created_at=doc.created_at.isoformat() if doc.created_at else "",
            updated_at=doc.updated_at.isoformat() if doc.updated_at else "",
        )


class DocumentListResponse(BaseModel):
    items: list[DocumentInfo] = Field(default_factory=list)
    total: int = Field(..., ge=0, description="总文档数")
