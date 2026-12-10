"""FastAPI 依赖注入：当前用户、限流器"""
from typing import Annotated

from fastapi import Depends, Header
from jwt import PyJWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import (
    AccountDisabledException,
    TokenExpiredException,
    TokenInvalidException,
    UserNotFoundException,
)
from app.core.security import decode_token
from app.db.session import get_db
from app.models.user import User
from app.services.user_service import UserService


# ===================== 数据库会话依赖 =====================
DBSession = Annotated[AsyncSession, Depends(get_db)]


# ===================== 当前用户依赖 =====================
async def get_current_user(
    db: DBSession,
    authorization: str | None = Header(default=None),
) -> User:
    """
    解析 Authorization: Bearer <token>
    - 校验 JWT
    - 查询用户
    - 检查账户状态
    """
    if not authorization:
        raise TokenInvalidException("未提供认证令牌")

    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise TokenInvalidException("Authorization 格式错误，应为 'Bearer <token>'")

    token = parts[1]

    try:
        payload = decode_token(token, expected_type="access")
    except PyJWTError as e:
        # 区分过期 / 非法
        if "expired" in str(e).lower():
            raise TokenExpiredException("访问令牌已过期")
        raise TokenInvalidException(f"无效的访问令牌：{e}")

    sub = payload.get("sub")
    if not sub:
        raise TokenInvalidException("令牌缺少 subject 声明")

    try:
        user_id = int(sub)
    except (TypeError, ValueError):
        raise TokenInvalidException("令牌 subject 格式错误")

    service = UserService(db)
    try:
        user = await service.get_by_id(user_id)
    except UserNotFoundException:
        raise TokenInvalidException("令牌对应的用户不存在")

    if user.status != 1:
        raise AccountDisabledException("账户已被禁用")

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
