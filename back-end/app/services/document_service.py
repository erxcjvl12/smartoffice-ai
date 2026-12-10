"""
文档服务层：处理上传、解析、查询、删除
"""
from __future__ import annotations

import os
from typing import List, Optional, Tuple

from loguru import logger
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import BadRequestException, NotFoundException
from app.models.document import Document
from app.models.user import User
from app.utils.kimi_client import get_kimi_client


# ===================== 工具 =====================

# 扩展名 → 语义类型（用于前端图标）
_EXT_TYPE_MAP = {
    "pdf": "pdf",
    "doc": "doc", "docx": "doc",
    "xls": "xls", "xlsx": "xls", "csv": "xls",
    "ppt": "ppt", "pptx": "ppt",
    "txt": "txt", "md": "txt", "log": "txt",
    "html": "code", "json": "code", "yaml": "code", "yml": "code", "ini": "code", "conf": "code",
    "py": "code", "js": "code", "ts": "code", "tsx": "code", "java": "code",
    "c": "code", "cpp": "code", "cxx": "code", "cc": "code", "cs": "code",
    "go": "code", "css": "code", "php": "code",
}


def _infer_type(ext: str) -> str:
    return _EXT_TYPE_MAP.get(ext.lower(), "txt")


def _get_ext(filename: str) -> str:
    """取扩展名（小写，无点）"""
    if "." not in filename:
        return ""
    return filename.rsplit(".", 1)[-1].lower()


# ===================== 服务类 =====================

class DocumentService:
    """文档服务：上传 / 列表 / 删除 / 取内容"""

    MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB（Kimi 限制）

    def __init__(self, db: AsyncSession):
        self.db = db

    # ---------- 上传 ----------

    async def upload(
        self,
        *,
        user: User,
        filename: str,
        content: bytes,
        content_type: str,
    ) -> Document:
        """
        上传文档到 Kimi 并入库
        - 校验白名单
        - 校验大小
        - 调 Kimi /v1/files
        - 同步尝试拉一次解析文本（ready 时直接缓存）
        """
        ext = _get_ext(filename)
        if not ext:
            raise BadRequestException("文件缺少扩展名")

        if ext not in settings.kimi_allowed_ext_list:
            raise BadRequestException(
                f"不支持的文件类型: .{ext}（支持：{', '.join(settings.kimi_allowed_ext_list)}）"
            )

        if len(content) > self.MAX_FILE_SIZE:
            raise BadRequestException(
                f"文件过大（{len(content)/1024/1024:.1f}MB > 100MB）"
            )

        if len(content) == 0:
            raise BadRequestException("文件为空")

        client = get_kimi_client()

        # 1) 调 Kimi 上传
        result = client.upload(
            filename=filename,
            content=content,
            content_type=content_type or "application/octet-stream",
        )
        meta = result.file

        # 2) 写入 DB
        doc = Document(
            user_id=user.id,
            kimi_file_id=meta.id,
            filename=filename,
            file_ext=ext,
            file_type=_infer_type(ext),
            file_size=meta.bytes or len(content),
            purpose=meta.purpose or "file-extract",
            status=meta.status or "processing",
        )
        self.db.add(doc)
        await self.db.flush()  # 拿 id

        # 3) 若 status == ready/ok，立即拉取解析文本缓存
        #    Kimi API 文档示例是 "ready"，实测小文件可能直接返回 "ok"
        if doc.status in ("ready", "ok"):
            await self._refetch_text(doc)
        else:
            logger.info(
                f"文档 #{doc.id} Kimi 状态为 {doc.status}，"
                f"前端可后续触发 retry 拉取"
            )

        return doc

    # ---------- 重试拉取 ----------

    async def retry_fetch(self, doc: Document) -> Document:
        """重新拉取 Kimi 解析文本（异步任务用）"""
        await self._refetch_text(doc)
        return doc

    async def _refetch_text(self, doc: Document) -> None:
        """从 Kimi 拉取解析文本并写回 doc.extracted_text"""
        try:
            client = get_kimi_client()
            text = client.get_content(doc.kimi_file_id)
            doc.extracted_text = text
            doc.extracted_chars = len(text)
            # 归一化为 "ready"（Kimi 原生可能返回 "ok" / "ready" / "processing"）
            if doc.status in ("ready", "ok", "processing"):
                doc.status = "ready"
        except Exception as e:
            logger.warning(f"拉取文档 #{doc.id} 解析内容失败: {e}")
            doc.status = "failed"
            doc.error_message = str(e)[:500]

    # ---------- 查询 ----------

    async def list_by_user(self, user_id: int) -> Tuple[List[Document], int]:
        """列出当前用户的所有文档（按 created_at desc）"""
        stmt = (
            select(Document)
            .where(Document.user_id == user_id)
            .order_by(Document.created_at.desc())
        )
        result = await self.db.execute(stmt)
        items = list(result.scalars().all())

        count_stmt = select(func.count(Document.id)).where(Document.user_id == user_id)
        total = (await self.db.execute(count_stmt)).scalar_one() or 0
        return items, int(total)

    async def get_owned(self, doc_id: int, user_id: int) -> Document:
        """取单条并校验归属"""
        doc = await self.db.get(Document, doc_id)
        if not doc or doc.user_id != user_id:
            raise NotFoundException("文档不存在或无权限")
        return doc

    async def get_owned_by_kimi_id(self, kimi_file_id: str, user_id: int) -> Optional[Document]:
        """通过 Kimi file_id 取（聊天塞 context 用）"""
        stmt = select(Document).where(
            Document.kimi_file_id == kimi_file_id,
            Document.user_id == user_id,
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_many_by_kimi_ids(
        self, kimi_file_ids: List[str], user_id: int
    ) -> List[Document]:
        """批量取（聊天一次可能附多个文件）"""
        if not kimi_file_ids:
            return []
        stmt = select(Document).where(
            Document.user_id == user_id,
            Document.kimi_file_id.in_(kimi_file_ids),
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    # ---------- 删除 ----------

    async def delete(self, doc: Document) -> None:
        """删除：先 Kimi 远端 → 再 DB"""
        try:
            get_kimi_client().delete(doc.kimi_file_id)
        except Exception as e:
            logger.warning(f"Kimi 远端删除失败（不阻塞）: {e}")
        await self.db.delete(doc)
