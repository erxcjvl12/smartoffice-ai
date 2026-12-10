"""
认证相关辅助接口：邮箱验证码 / 忘记密码 / 重置密码

完整实现（不再是占位 501）：
- POST /api/v1/auth/verification-code       发送邮箱验证码
- POST /api/v1/auth/verify-code             校验验证码（可选接口，常见流程内嵌到 register/reset）
- POST /api/v1/auth/forgot-password         忘记密码（发送重置验证码）
- POST /api/v1/auth/reset-password          重置密码（凭邮箱+验证码设置新密码）

安全策略：
- 验证码 6 位数字，5 分钟有效
- 同一邮箱 60 秒冷却 + 每小时最多 10 次
- 校验失败 5 次后该条验证码失效
- 一次性消费：通过后立即标记为 used
- 限流：IP 维度
"""
from datetime import datetime

from fastapi import APIRouter, Request, status
from loguru import logger
from sqlalchemy import select

from app.api.deps import DBSession
from app.core.config import settings
from app.core.exceptions import BadRequestException
from app.core.security import hash_password, validate_password_strength, verify_password
from app.models.user import User
from app.schemas.common import APIResponse
from app.schemas.verification import (
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    ResetPasswordRequest,
    SendVerificationCodeRequest,
    SendVerificationCodeResponse,
    VerifyCodeRequest,
    VerifyCodeResponse,
)
from app.services.email_service import EmailService
from app.services.user_service import UserService
from app.services.verification_service import VerificationService
from app.utils.rate_limit import limiter


router = APIRouter(prefix="/auth", tags=["认证-辅助"])


# ===================== 1. 发送验证码 =====================
@router.post(
    "/verification-code",
    response_model=APIResponse[SendVerificationCodeResponse],
    summary="发送邮箱验证码",
    description="""
**用途**：注册 / 登录 / 重置密码 时获取 6 位数字验证码

**业务规则**：
- 同邮箱 60 秒冷却，1 小时最多 10 次
- 验证码 5 分钟有效
- 开发环境（MAIL_BACKEND=console）验证码会打印到服务端日志
- 生产环境通过 SMTP 发送

**限流**：30 次/分钟/IP
""",
)
@limiter.limit(settings.RATE_LIMIT_VERIFICATION_CODE)
async def send_verification_code(
    request: Request,
    body: SendVerificationCodeRequest,
    db: DBSession,
) -> APIResponse[SendVerificationCodeResponse]:
    """发送验证码到指定邮箱"""
    email = body.email.lower().strip()
    purpose = body.purpose

    # 业务预检：
    # - register：邮箱必须未被注册
    # - reset_password：邮箱必须已注册
    # - login / change_email：暂不强制（前端用）
    if purpose == "register":
        service = UserService(db)
        if await service.get_by_email(email):
            raise BadRequestException("该邮箱已被注册，请直接登录")
    elif purpose == "reset_password":
        service = UserService(db)
        # 即便邮箱未注册也返回成功（防邮箱枚举）
        # 但不发邮件
        if not await service.get_by_email(email):
            return APIResponse(
                message="如该邮箱已注册，验证码已发送",
                data=SendVerificationCodeResponse(
                    sent=True,
                    expires_in=VerificationService.CODE_TTL_SECONDS,
                ),
            )

    service = VerificationService(db)
    code = await service.create_verification(
        email=email,
        purpose=purpose,
        ip_address=request.client.host if request.client else None,
    )

    # 发送邮件（开发环境仅打印日志）
    sent = await EmailService.send_verification_code(
        to_email=email,
        code=code,
        purpose=purpose,
        ttl_seconds=VerificationService.CODE_TTL_SECONDS,
    )

    if not sent:
        raise BadRequestException("邮件发送失败，请稍后重试")

    return APIResponse(
        message="验证码已发送，请查收邮箱",
        data=SendVerificationCodeResponse(
            sent=True,
            expires_in=VerificationService.CODE_TTL_SECONDS,
        ),
    )


# ===================== 2. 校验验证码（可选独立接口） =====================
@router.post(
    "/verify-code",
    response_model=APIResponse[VerifyCodeResponse],
    summary="校验邮箱验证码（不消费）",
    description="""
**用途**：前端在提交注册/重置前可预先校验，体验更流畅

**注意**：此接口**不会**消费验证码；真正消费发生在 register/reset-password 流程中。
若需"一次一用"，请将 verify_code=false 提交到对应业务接口（默认行为）。

**限流**：30 次/分钟/IP
""",
)
@limiter.limit(settings.RATE_LIMIT_VERIFICATION_CODE)
async def verify_code(
    request: Request,
    body: VerifyCodeRequest,
    db: DBSession,
) -> APIResponse[VerifyCodeResponse]:
    """校验验证码（不消费）"""
    email = body.email.lower().strip()

    # 单独查一次用于校验（不增加 attempts 计数）
    service = VerificationService(db)
    record = await service._get_latest_active(email, body.purpose)  # noqa: SLF001
    if not record:
        raise BadRequestException("验证码无效或已过期")

    if not verify_password(body.code, record.code_hash):
        raise BadRequestException("验证码错误")

    remaining = max(0, int((record.expires_at - datetime.utcnow()).total_seconds()))
    return APIResponse(
        message="验证码正确",
        data=VerifyCodeResponse(valid=True, expires_in=remaining),
    )


# ===================== 3. 忘记密码（发送重置验证码） =====================
@router.post(
    "/forgot-password",
    response_model=APIResponse[ForgotPasswordResponse],
    status_code=status.HTTP_200_OK,
    summary="忘记密码 - 发送重置验证码",
    description="""
**业务流程**：
1. 用户提交注册邮箱
2. 若邮箱存在，生成并发送 6 位重置验证码
3. 邮箱不存在时也返回成功（防邮箱枚举）

**限流**：10 次/小时/IP
""",
)
@limiter.limit(settings.RATE_LIMIT_FORGOT_PASSWORD)
async def forgot_password(
    request: Request,
    body: ForgotPasswordRequest,
    db: DBSession,
) -> APIResponse[ForgotPasswordResponse]:
    """发送密码重置验证码"""
    email = body.email.lower().strip()
    purpose = "reset_password"

    # 邮箱必须存在（同时也是注册防护）
    service = UserService(db)
    user = await service.get_by_email(email)
    if not user:
        # 防邮箱枚举：邮箱不存在也返回成功响应
        return APIResponse(
            message="如该邮箱已注册，验证码已发送",
            data=ForgotPasswordResponse(
                sent=True,
                message="如该邮箱已注册，验证码已发送",
            ),
        )

    # 生成并发送验证码
    code_service = VerificationService(db)
    code = await code_service.create_verification(
        email=email,
        purpose=purpose,
        ip_address=request.client.host if request.client else None,
    )
    sent = await EmailService.send_verification_code(
        to_email=email,
        code=code,
        purpose=purpose,
        ttl_seconds=VerificationService.CODE_TTL_SECONDS,
    )
    if not sent:
        raise BadRequestException("邮件发送失败，请稍后重试")

    return APIResponse(
        message="重置验证码已发送，请查收邮箱",
        data=ForgotPasswordResponse(sent=True, message="重置验证码已发送"),
    )


# ===================== 4. 重置密码 =====================
@router.post(
    "/reset-password",
    response_model=APIResponse[None],
    summary="重置密码",
    description="""
**业务流程**：
1. 校验邮箱 + 验证码（必须有效且未使用）
2. 验证新密码强度
3. bcrypt 重哈希入库
4. 撤销该用户的所有会话（通过修改密码哈希即可让旧 token 失效）

**安全**：
- 验证码一次性使用
- 新密码不能与旧密码相同
""",
)
@limiter.limit(settings.RATE_LIMIT_FORGOT_PASSWORD)
async def reset_password(
    request: Request,
    body: ResetPasswordRequest,
    db: DBSession,
) -> APIResponse[None]:
    """凭邮箱+验证码重置密码"""
    email = body.email.lower().strip()

    # 1) 校验新密码强度
    ok, msg = validate_password_strength(body.new_password)
    if not ok:
        raise BadRequestException(msg)

    # 2) 校验并消费验证码
    code_service = VerificationService(db)
    await code_service.verify_and_consume(
        email=email, code=body.verification_code, purpose="reset_password"
    )

    # 3) 定位用户
    stmt = select(User).where(User.email == email)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    if not user:
        raise BadRequestException("用户不存在")

    # 4) 新密码不能与旧密码相同
    if verify_password(body.new_password, user.password_hash):
        raise BadRequestException("新密码不能与旧密码相同")

    # 5) 更新密码哈希
    user.password_hash = hash_password(body.new_password)
    await db.flush()
    logger.info(f"[重置密码] 成功 user_id={user.id} email={email}")

    return APIResponse(message="密码重置成功，请使用新密码登录", data=None)
