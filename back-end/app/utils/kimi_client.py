"""
Kimi 文件解析客户端（仅用于文档解析，不参与对话）

参考：https://platform.kimi.com/docs/api/files-upload

主要端点：
  POST   /v1/files            上传文件（multipart/form-data，purpose=file-extract）
  GET    /v1/files/{id}       获取元数据
  GET    /v1/files/{id}/content  获取解析后的纯文本
  DELETE /v1/files/{id}       删除远端文件
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

import httpx
from loguru import logger

from app.core.config import settings
from app.core.exceptions import ServiceUnavailableException, BadRequestException


# ===================== 数据结构 =====================

@dataclass
class KimiFileMeta:
    """Kimi 文件上传成功后的元数据"""
    id: str
    bytes: int
    filename: str
    purpose: str
    status: str  # "ready" / "processing" / "failed"
    status_details: str = ""


@dataclass
class KimiUploadResult:
    file: KimiFileMeta


# ===================== 客户端 =====================

class KimiClient:
    """
    Kimi / Moonshot 文件解析 API 客户端（同步版）

    用法：
        client = KimiClient()
        result = client.upload(filename, content_bytes, content_type)
        text   = client.get_content(file_id)
    """

    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        self.api_key = api_key or settings.KIMI_API_KEY
        self.base_url = (base_url or settings.KIMI_BASE_URL).rstrip("/")
        if not self.api_key:
            # 不在 init 抛错，让上层在调用时再决定如何处理
            logger.warning("KIMI_API_KEY 未配置，文件解析将不可用")

    # ---------- 通用 HTTP ----------

    def _headers(self, *, json: bool = True) -> dict:
        h = {"Authorization": f"Bearer {self.api_key}"}
        if json:
            h["Content-Type"] = "application/json"
        return h

    def _ensure_key(self) -> None:
        if not self.api_key:
            raise ServiceUnavailableException("Kimi 文件解析服务未配置 API Key")

    # ---------- 上传文件 ----------

    def upload(
        self,
        *,
        filename: str,
        content: bytes,
        content_type: str = "application/octet-stream",
        purpose: str = "file-extract",
    ) -> KimiUploadResult:
        """
        上传文件到 Kimi /v1/files
        返回 KimiFileMeta（含 id / status / bytes / filename）
        """
        self._ensure_key()
        url = f"{self.base_url}/files"
        files = {
            "file": (filename, content, content_type),
        }
        data = {"purpose": purpose}
        try:
            with httpx.Client(timeout=settings.KIMI_UPLOAD_TIMEOUT) as cli:
                resp = cli.post(
                    url,
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    files=files,
                    data=data,
                )
        except httpx.HTTPError as e:
            logger.error(f"Kimi upload 网络错误: {e}")
            raise ServiceUnavailableException(f"文件上传到 Kimi 失败: {e}")

        if resp.status_code >= 400:
            logger.error(f"Kimi upload {resp.status_code}: {resp.text[:500]}")
            # 4xx 直接抛给前端，5xx 视为网关错误
            if 400 <= resp.status_code < 500:
                raise BadRequestException(
                    f"Kimi 拒绝上传：{resp.text[:200] or resp.status_code}"
                )
            raise ServiceUnavailableException(
                f"Kimi 服务异常（{resp.status_code}）"
            )

        body = resp.json()
        if "error" in body:
            raise BadRequestException(f"Kimi 错误: {body['error']}")

        # Kimi 返回的字段：id, object, bytes, created_at, filename, purpose, status
        meta = KimiFileMeta(
            id=body.get("id", ""),
            bytes=int(body.get("bytes", 0) or 0),
            filename=body.get("filename", filename),
            purpose=body.get("purpose", purpose),
            status=body.get("status", "ready"),
            status_details=body.get("status_details", "") or "",
        )
        return KimiUploadResult(file=meta)

    # ---------- 拉取解析文本 ----------

    def get_content(self, file_id: str) -> str:
        """
        拉取 Kimi 解析后的纯文本
        GET /v1/files/{file_id}/content  →  text/plain
        """
        self._ensure_key()
        if not file_id:
            raise BadRequestException("file_id 不能为空")
        url = f"{self.base_url}/files/{file_id}/content"
        try:
            with httpx.Client(timeout=settings.KIMI_EXTRACT_TIMEOUT) as cli:
                resp = cli.get(
                    url,
                    headers={"Authorization": f"Bearer {self.api_key}"},
                )
        except httpx.HTTPError as e:
            logger.error(f"Kimi get_content 网络错误: {e}")
            raise ServiceUnavailableException(f"读取文件内容失败: {e}")

        if resp.status_code >= 400:
            logger.error(f"Kimi get_content {resp.status_code}: {resp.text[:300]}")
            if resp.status_code == 404:
                raise BadRequestException("文件不存在或已过期")
            if 400 <= resp.status_code < 500:
                raise BadRequestException(
                    f"Kimi 拒绝读取：{resp.text[:200] or resp.status_code}"
                )
            raise ServiceUnavailableException(
                f"Kimi 服务异常（{resp.status_code}）"
            )

        # Kimi 返回的 content 是 text/plain
        text = resp.text or ""
        # 单文件超长截断（避免塞爆 prompt）
        if len(text) > settings.KIMI_MAX_EXTRACT_CHARS:
            text = text[: settings.KIMI_MAX_EXTRACT_CHARS] + "\n\n[... 内容过长已截断 ...]"
        return text

    # ---------- 删除远端文件 ----------

    def delete(self, file_id: str) -> bool:
        """
        删除远端 Kimi 文件
        删除失败不抛异常（Kimi 端的回收有兜底）
        """
        if not self.api_key or not file_id:
            return False
        url = f"{self.base_url}/files/{file_id}"
        try:
            with httpx.Client(timeout=10) as cli:
                resp = cli.delete(
                    url,
                    headers={"Authorization": f"Bearer {self.api_key}"},
                )
            return 200 <= resp.status_code < 300
        except httpx.HTTPError as e:
            logger.warning(f"Kimi delete 失败（{file_id}）: {e}")
            return False


# ===================== 单例 =====================

_client: Optional[KimiClient] = None


def get_kimi_client() -> KimiClient:
    """全局 Kimi 客户端单例"""
    global _client
    if _client is None:
        _client = KimiClient()
    return _client
