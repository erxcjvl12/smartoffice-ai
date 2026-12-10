"""通用响应模型（符合 PRD 第 4.3.1 节统一格式）"""
from datetime import datetime
from typing import Any, Generic, List, Optional, TypeVar

from pydantic import BaseModel, ConfigDict, Field


T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    """
    统一响应包装
    {
      "code": 200,
      "message": "success",
      "data": ...,
      "timestamp": 1720886400
    }
    """

    code: int = Field(default=200, description="业务状态码")
    message: str = Field(default="success", description="提示信息")
    data: Optional[T] = Field(default=None, description="业务数据")
    timestamp: int = Field(
        default_factory=lambda: int(datetime.utcnow().timestamp()),
        description="服务器时间戳（秒）",
    )


class PaginationMeta(BaseModel):
    """分页元数据"""

    total: int = Field(..., ge=0, description="总数")
    page: int = Field(..., ge=1, description="当前页")
    page_size: int = Field(..., ge=1, le=100, description="每页数量")


class PaginationResponse(BaseModel, Generic[T]):
    """分页响应"""

    items: List[T] = Field(default_factory=list)
    meta: PaginationMeta


class ErrorPayload(BaseModel):
    """错误详情"""

    field: Optional[str] = Field(default=None, description="出错的字段名")
    reason: str = Field(..., description="错误原因")


class ErrorResponse(BaseModel):
    """错误响应（4xx/5xx）"""

    code: int
    message: str
    errors: Optional[List[ErrorPayload]] = None
    timestamp: int = Field(
        default_factory=lambda: int(datetime.utcnow().timestamp())
    )
