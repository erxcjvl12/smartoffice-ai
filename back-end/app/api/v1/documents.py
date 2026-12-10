"""
文档相关 API 路由
- POST   /api/v1/documents/upload      上传文件 → Kimi 解析 → 入库
- GET    /api/v1/documents             列表（当前用户）
- DELETE /api/v1/documents/{id}        删除
- POST   /api/v1/documents/{id}/retry  重新拉取 Kimi 解析文本
"""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, File, Form, Query, UploadFile, status
from loguru import logger

from app.api.deps import CurrentUser, DBSession
from app.core.exceptions import BadRequestException
from app.schemas.common import APIResponse
from app.schemas.document import DocumentInfo, DocumentListResponse
from app.services.document_service import DocumentService


router = APIRouter(prefix="/documents", tags=["文档"])


# ===================== 1. 上传文档 =====================

@router.post(
    "/upload",
    response_model=APIResponse[DocumentInfo],
    status_code=status.HTTP_201_CREATED,
    summary="上传文档到 Kimi 解析并入库",
)
async def upload_document(
    current_user: CurrentUser,
    db: DBSession,
    file: UploadFile = File(..., description="要上传的文档文件"),
) -> APIResponse[DocumentInfo]:
    """
    流程：
      1. 校验文件类型/大小
      2. 转发给 Kimi /v1/files（purpose=file-extract）
      3. 元数据入库 documents 表
      4. 若 Kimi 状态 ready → 立即拉一次解析文本缓存
    """
    if not file or not file.filename:
        raise BadRequestException("未提供文件")

    # 读内容
    content = await file.read()
    if not content:
        raise BadRequestException("文件为空")

    service = DocumentService(db)
    doc = await service.upload(
        user=current_user,
        filename=file.filename,
        content=content,
        content_type=file.content_type or "application/octet-stream",
    )
    await db.commit()
    await db.refresh(doc)

    return APIResponse(
        message="上传成功" if doc.status == "ready" else "上传成功，解析中...",
        data=DocumentInfo.from_orm_obj(doc),
    )


# ===================== 2. 文档列表 =====================

@router.get(
    "",
    response_model=APIResponse[DocumentListResponse],
    summary="获取当前用户的文档列表",
)
async def list_documents(
    current_user: CurrentUser,
    db: DBSession,
    q: Optional[str] = Query(default=None, description="按文件名模糊搜索"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> APIResponse[DocumentListResponse]:
    service = DocumentService(db)
    items, total = await service.list_by_user(current_user.id)

    if q:
        ql = q.lower()
        items = [d for d in items if ql in (d.filename or "").lower()]

    # 分页
    items = items[offset: offset + limit]

    return APIResponse(
        message="ok",
        data=DocumentListResponse(
            items=[DocumentInfo.from_orm_obj(d) for d in items],
            total=total,
        ),
    )


# ===================== 3. 删除文档 =====================

@router.delete(
    "/{doc_id}",
    response_model=APIResponse[None],
    summary="删除文档（远端 Kimi + DB）",
)
async def delete_document(
    doc_id: int,
    current_user: CurrentUser,
    db: DBSession,
) -> APIResponse[None]:
    service = DocumentService(db)
    doc = await service.get_owned(doc_id, current_user.id)
    await service.delete(doc)
    await db.commit()
    return APIResponse(message="已删除", data=None)


# ===================== 4. 重试拉取解析 =====================

@router.post(
    "/{doc_id}/retry",
    response_model=APIResponse[DocumentInfo],
    summary="重试从 Kimi 拉取解析文本",
)
async def retry_document(
    doc_id: int,
    current_user: CurrentUser,
    db: DBSession,
) -> APIResponse[DocumentInfo]:
    service = DocumentService(db)
    doc = await service.get_owned(doc_id, current_user.id)
    await service.retry_fetch(doc)
    await db.commit()
    await db.refresh(doc)
    return APIResponse(message="ok", data=DocumentInfo.from_orm_obj(doc))


# ===================== 5. 单条详情（可选） =====================

@router.get(
    "/{doc_id}",
    response_model=APIResponse[DocumentInfo],
    summary="获取单条文档元数据",
)
async def get_document(
    doc_id: int,
    current_user: CurrentUser,
    db: DBSession,
) -> APIResponse[DocumentInfo]:
    service = DocumentService(db)
    doc = await service.get_owned(doc_id, current_user.id)
    return APIResponse(message="ok", data=DocumentInfo.from_orm_obj(doc))
