"""认证相关 Pydantic 模型（简化版：基于用户名）"""
import re

from pydantic import BaseModel, ConfigDict, Field, field_validator


# ===================== 注册请求 =====================
class RegisterRequest(BaseModel):
    """POST /api/v1/auth/register 入参（仅用户名+密码）"""

    model_config = ConfigDict(extra="forbid")

    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    password: str = Field(..., min_length=8, max_length=32, description="密码")

    @field_validator("username")
    @classmethod
    def _check_username(cls, v: str) -> str:
        """用户名：仅字母、数字、下划线；不能以数字开头"""
        if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", v):
            raise ValueError("用户名只能包含字母、数字、下划线，且不能以数字开头")
        return v


# ===================== 登录请求 =====================
class LoginRequest(BaseModel):
    """POST /api/v1/auth/login 入参（基于用户名）"""

    model_config = ConfigDict(extra="forbid")

    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    password: str = Field(..., min_length=1, max_length=128, description="密码")
    remember_me: bool = Field(default=False, description="记住登录状态")


# ===================== Token 刷新请求 =====================
class RefreshTokenRequest(BaseModel):
    """POST /api/v1/auth/refresh 入参"""

    model_config = ConfigDict(extra="forbid")

    refresh_token: str = Field(..., min_length=10, description="刷新令牌")


# ===================== 用户信息返回 =====================
class UserInfo(BaseModel):
    """用户信息（不含敏感字段）"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str | None = None
    avatar: str | None = None
    phone: str | None = None
    role: str
    status: int


# ===================== 注册响应 =====================
class RegisterResponse(BaseModel):
    """POST /api/v1/auth/register 出参"""

    user_id: int
    username: str
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # 秒


# ===================== 登录响应 =====================
class LoginResponse(BaseModel):
    """POST /api/v1/auth/login 出参"""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserInfo


# ===================== 刷新响应 =====================
class RefreshResponse(BaseModel):
    """POST /api/v1/auth/refresh 出参"""

    access_token: str
    token_type: str = "bearer"
    expires_in: int
