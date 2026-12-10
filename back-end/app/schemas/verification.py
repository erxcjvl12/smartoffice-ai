"""
认证辅助接口 Pydantic 模型
- 邮箱验证码 / 校验 / 忘记密码 / 重置密码
"""
from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ===================== 发送验证码 =====================
class SendVerificationCodeRequest(BaseModel):
    """POST /api/v1/auth/verification-code 入参"""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr = Field(..., description="目标邮箱")
    purpose: str = Field(
        default="register",
        pattern="^(register|login|reset_password|change_email)$",
        description="用途：register/login/reset_password/change_email",
    )


class SendVerificationCodeResponse(BaseModel):
    """POST /api/v1/auth/verification-code 出参"""

    sent: bool = True
    expires_in: int = 300  # 5 分钟
    message: str = "验证码已发送"


# ===================== 校验验证码（不消费） =====================
class VerifyCodeRequest(BaseModel):
    """POST /api/v1/auth/verify-code 入参"""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr = Field(..., description="邮箱")
    code: str = Field(..., min_length=4, max_length=8, description="验证码")
    purpose: str = Field(
        default="register",
        pattern="^(register|login|reset_password|change_email)$",
        description="用途",
    )


class VerifyCodeResponse(BaseModel):
    """POST /api/v1/auth/verify-code 出参"""

    valid: bool = True
    expires_in: int = 0  # 剩余秒数


# ===================== 忘记密码 =====================
class ForgotPasswordRequest(BaseModel):
    """POST /api/v1/auth/forgot-password 入参"""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr = Field(..., description="注册邮箱")


class ForgotPasswordResponse(BaseModel):
    """POST /api/v1/auth/forgot-password 出参"""

    sent: bool = True
    message: str = "如该邮箱已注册，验证码已发送"


# ===================== 重置密码 =====================
class ResetPasswordRequest(BaseModel):
    """POST /api/v1/auth/reset-password 入参"""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr = Field(..., description="注册邮箱")
    verification_code: str = Field(
        ..., min_length=4, max_length=8, description="重置验证码"
    )
    new_password: str = Field(..., min_length=8, max_length=32, description="新密码")
