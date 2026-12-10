"""用户相关 Pydantic 模型（资料查看 / 修改）"""
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserProfile(BaseModel):
    """GET /api/v1/users/me 出参"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    avatar: str | None = None
    phone: str | None = None
    role: str
    quota_daily: int
    quota_used: int
    created_at: str
    last_login_at: str | None = None


class UserProfileUpdate(BaseModel):
    """PATCH /api/v1/users/me 入参"""

    model_config = ConfigDict(extra="forbid")

    username: str | None = Field(default=None, min_length=3, max_length=50)
    avatar: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=20)


class ChangePasswordRequest(BaseModel):
    """POST /api/v1/users/me/password 入参"""

    model_config = ConfigDict(extra="forbid")

    old_password: str = Field(..., min_length=1, description="当前密码")
    new_password: str = Field(..., min_length=8, max_length=32, description="新密码")
