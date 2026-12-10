"""DeepSeek AI chat - SSE streaming endpoint (支持 Kimi 文档附件)"""
import json
from typing import Literal, Optional

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from loguru import logger
from pydantic import BaseModel, Field

from app.api.deps import CurrentUser, DBSession
from app.core.config import settings
from app.schemas.common import APIResponse
from app.services.deepseek_service import ensure_configured, resolve_model, stream_events
from app.services.document_service import DocumentService
from app.utils.kimi_client import get_kimi_client


router = APIRouter(prefix="/chat", tags=["AI dialogue"])

# ===================== 请求模型 =====================

class ChatMessage(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str = Field(min_length=1)


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(..., min_length=1, description="对话历史")
    model: str | None = Field(default=None)
    mode: Literal["quick", "deep"] | None = None
    # 附件：Kimi file_id 列表（来自 documents.upload 返回的 kimi_file_id）
    attachments: Optional[list[str]] = Field(
        default=None,
        description="本次对话附带的文档 Kimi file_id 列表",
    )


# ===================== Prompt 工具 =====================

_SYSTEM_DOC_GUARD = (
    "你是 SmartOffice AI，由 DeepSeek 驱动的智能办公助手。"
    "下面可能附带了用户上传的文档解析内容（来自 Kimi 文件解析服务）。"
    "请严格基于这些文档内容回答用户的问题；"
    "如果文档中找不到答案，请明确告知用户并给出你自己的判断（不要编造）。"
)

_TRUNCATION_HINT = (
    "\n\n[... 文档内容过长，以下为截断部分，已省略中间段落 ...]\n\n"
)


def _build_attachment_block(attachments_meta: list[dict]) -> str:
    """
    把附件解析内容拼成一段 system 文本
    每篇文档带文件名 + 字符数标记
    """
    if not attachments_meta:
        return ""

    blocks: list[str] = []
    for m in attachments_meta:
        filename = m.get("filename") or "未命名"
        text = m.get("extracted_text") or ""
        chars = m.get("extracted_chars") or len(text)
        if not text:
            blocks.append(
                f"### 文档：{filename}\n"
                f"（文档状态：{m.get('status', 'unknown')}，"
                f"未取到解析内容）"
            )
            continue
        blocks.append(
            f"### 文档：{filename}（约 {chars} 字）\n"
            f"```\n{text}\n```"
        )
    return "\n\n".join(blocks)


def _assemble_messages(
    user_messages: list[dict],
    attachment_block: str,
) -> list[dict]:
    """
    装配给 DeepSeek 的最终 messages：
    1. system 指令
    2. （若有附件）追加一个 system 消息装文档内容
    3. 用户的对话
    """
    msgs: list[dict] = [{"role": "system", "content": _SYSTEM_DOC_GUARD}]
    if attachment_block:
        msgs.append({
            "role": "system",
            "content": f"以下是用户上传的文档解析内容，请结合这些内容回答用户问题：\n\n{attachment_block}",
        })
    msgs.extend(user_messages)
    return msgs


# ===================== 拉取附件内容 =====================

async def _resolve_attachments(
    db,
    user_id: int,
    attachment_ids: list[str],
) -> list[dict]:
    """
    把 Kimi file_id 列表 → 解析内容列表
    - 优先用 DB 缓存的 extracted_text
    - 缓存为空时实时拉 Kimi
    - 单文件失败不阻塞其他文件（标记为失败附在文本里）
    """
    if not attachment_ids:
        return []

    service = DocumentService(db)
    # 1) 查 DB
    docs = await service.get_many_by_kimi_ids(attachment_ids, user_id)
    found_map = {d.kimi_file_id: d for d in docs}

    # 2) 缺失的（可能前端传了未入库的）跳过
    out: list[dict] = []
    for fid in attachment_ids:
        doc = found_map.get(fid)
        if not doc:
            logger.warning(f"附件 {fid} 不属于当前用户或不存在，跳过")
            out.append({
                "filename": fid,
                "status": "not_found",
                "extracted_text": "",
                "extracted_chars": 0,
            })
            continue

        # 缓存有效 → 直接用
        if doc.extracted_text and doc.status == "ready":
            out.append({
                "filename": doc.filename,
                "status": "ready",
                "extracted_text": doc.extracted_text,
                "extracted_chars": doc.extracted_chars,
            })
            continue

        # 缓存缺失 → 实时拉 Kimi
        try:
            text = get_kimi_client().get_content(doc.kimi_file_id)
            doc.extracted_text = text
            doc.extracted_chars = len(text)
            doc.status = "ready"
            doc.error_message = None
            out.append({
                "filename": doc.filename,
                "status": "ready",
                "extracted_text": text,
                "extracted_chars": len(text),
            })
        except Exception as e:
            logger.warning(f"拉取文档 {doc.kimi_file_id} 内容失败: {e}")
            doc.status = "failed"
            doc.error_message = str(e)[:500]
            out.append({
                "filename": doc.filename,
                "status": "failed",
                "extracted_text": f"（解析失败：{e}）",
                "extracted_chars": 0,
            })

    # 提交缓存更新
    try:
        await db.commit()
    except Exception as e:
        logger.warning(f"提交文档缓存更新失败（不阻塞）: {e}")
        await db.rollback()

    return out


# ===================== 流式调用 =====================

async def _stream(messages, model=None, mode=None):
    async for event in stream_events(messages, model, mode):
        yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
        if "e" in event:
            return
    yield "data: [DONE]\n\n"


# ===================== 路由 =====================

@router.get("/status", summary="DeepSeek 本地配置状态（不调用供应商）")
async def chat_status(current_user: CurrentUser) -> APIResponse[dict]:
    return APIResponse(data={
        "provider": "DeepSeek",
        "configured": bool(settings.DEEPSEEK_API_KEY.strip()),
        "verified": False,
        "model": settings.DEEPSEEK_MODEL,
        "reasoning_model": settings.DEEPSEEK_REASONING_MODEL,
    })


@router.post("/completions", summary="streaming chat（支持 Kimi 文档附件）")
async def chat_completions(
    body: ChatRequest,
    current_user: CurrentUser,
    db: DBSession,
):
    # 在发送 SSE 响应头或拉取附件前返回明确的配置/模型错误。
    ensure_configured()
    model_name, mode = resolve_model(body.model, body.mode)
    # 1) 拉取附件解析内容
    attachment_meta = await _resolve_attachments(
        db, current_user.id, body.attachments or []
    )
    attachment_block = _build_attachment_block(attachment_meta)

    # 2) 装配 messages
    final_messages = _assemble_messages(
        [message.model_dump() for message in body.messages], attachment_block
    )

    # 3) 统计 + 日志
    total_doc_chars = sum(m.get("extracted_chars", 0) for m in attachment_meta)
    logger.info(
        f"[chat] user={current_user.id} attachments={len(attachment_meta)} "
        f"doc_chars={total_doc_chars} msgs={len(final_messages)}"
    )

    return StreamingResponse(
        _stream(final_messages, model_name, mode),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
