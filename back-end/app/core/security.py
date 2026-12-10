"""安全工具：密码哈希 + JWT 签发与校验"""
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

import bcrypt
import jwt
from jwt import InvalidTokenError, PyJWTError

from app.core.config import settings


# ===================== 密码哈希 =====================

def hash_password(plain_password: str) -> str:
    """
    使用 bcrypt 哈希密码
    - 自动生成 salt（cost=12）
    - 不可逆；存储到数据库
    """
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    """
    验证密码：恒定时间比较，抵御时序攻击
    """
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            password_hash.encode("utf-8"),
        )
    except (ValueError, TypeError):
        # 数据库中存储的哈希格式异常
        return False


# ===================== JWT 工具 =====================

def _create_token(
    subject: str | int,
    token_type: str,
    expires_delta: timedelta,
    extra_claims: Optional[Dict[str, Any]] = None,
) -> str:
    """
    内部统一的 JWT 生成函数
    - subject: 用户 ID（字符串或整数）
    - token_type: 'access' | 'refresh'
    - expires_delta: 过期时长
    - extra_claims: 额外声明（如 role）
    """
    now = datetime.now(timezone.utc)
    payload: Dict[str, Any] = {
        "sub": str(subject),
        "type": token_type,
        "iat": int(now.timestamp()),
        "exp": int((now + expires_delta).timestamp()),
        "jti": f"{token_type}-{now.timestamp()}-{subject}",
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.APP_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_access_token(
    user_id: int | str,
    extra_claims: Optional[Dict[str, Any]] = None,
) -> str:
    """生成访问令牌（短期，60 分钟）"""
    return _create_token(
        subject=user_id,
        token_type="access",
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        extra_claims=extra_claims,
    )


def create_refresh_token(
    user_id: int | str,
    extra_claims: Optional[Dict[str, Any]] = None,
) -> str:
    """生成刷新令牌（长期，7 天）"""
    return _create_token(
        subject=user_id,
        token_type="refresh",
        expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        extra_claims=extra_claims,
    )


def decode_token(token: str, expected_type: Optional[str] = None) -> Dict[str, Any]:
    """
    解析并校验 JWT
    - 校验签名、过期时间
    - 若指定 expected_type，则强制校验 type 字段
    - 失败抛出 PyJWTError
    """
    try:
        payload = jwt.decode(
            token,
            settings.APP_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
    except PyJWTError:
        raise

    if expected_type and payload.get("type") != expected_type:
        raise PyJWTError(f"Invalid token type, expected '{expected_type}'")
    return payload


# ===================== 密码强度校验 =====================

def validate_password_strength(password: str) -> tuple[bool, str]:
    """
    密码强度校验
    - 长度 8-32 位
    - 至少包含大写字母
    - 至少包含小写字母
    - 至少包含数字
    返回 (是否通过, 错误信息)
    """
    if len(password) < 8 or len(password) > 32:
        return False, "密码长度必须在 8-32 位之间"
    if not any(c.isupper() for c in password):
        return False, "密码需包含至少一个大写字母"
    if not any(c.islower() for c in password):
        return False, "密码需包含至少一个小写字母"
    if not any(c.isdigit() for c in password):
        return False, "密码需包含至少一个数字"
    return True, ""