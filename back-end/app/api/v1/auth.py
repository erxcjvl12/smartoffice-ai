"""认证模块 API 路由（简化版：基于用户名）"""
from fastapi import APIRouter, Query, Request, status
from jwt import PyJWTError
from sqlalchemy import select

from app.api.deps import DBSession
from app.core.config import settings
from app.core.exceptions import BadRequestException
from app.core.security import decode_token
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RefreshTokenRequest,
    RefreshResponse,
    RegisterRequest,
    RegisterResponse,
    UserInfo,
)
from app.schemas.common import APIResponse
from app.services.user_service import UserService
from app.utils.rate_limit import limiter


router = APIRouter(prefix="/auth", tags=["认证"])


# ===================== 1. 用户注册 =====================
@router.post(
    "/register",
    response_model=APIResponse[RegisterResponse],
    status_code=status.HTTP_201_CREATED,
    summary="用户注册（仅用户名+密码）",
    description="""
**业务规则**（简化版）：
- username：3-50 字符，仅字母/数字/下划线，不能以数字开头
- password：8-32 位，含大小写字母 + 数字
- 邮箱/手机号/验证码：不再强制要求

**安全**：
- 密码 bcrypt 哈希（cost=12）
- 唯一性预检 + 数据库唯一索引双重保护
- 接口限流：5 次/小时/IP
""",
)
@limiter.limit(settings.RATE_LIMIT_REGISTER)
async def register(
    request: Request,
    body: RegisterRequest,
    db: DBSession,
) -> APIResponse[RegisterResponse]:
    """用户名+密码注册"""
    service = UserService(db)
    user, access, refresh = await service.register(
        username=body.username,
        password=body.password,
    )
    data = RegisterResponse(
        user_id=user.id,
        username=user.username,
        access_token=access,
        refresh_token=refresh,
        expires_in=UserService.calc_expires_in(),
    )
    return APIResponse(code=201, message="注册成功", data=data)


# ===================== 2. 用户登录 =====================
@router.post(
    "/login",
    response_model=APIResponse[LoginResponse],
    summary="用户登录（基于用户名）",
    description="""
**业务规则**（简化版）：
- username + password 验证
- 错误统一返回"用户名或密码错误"，防止用户名枚举
- remember_me=true：使用更长效的 refresh_token
- 接口限流：10 次/分钟/IP
""",
)
@limiter.limit(settings.RATE_LIMIT_LOGIN)
async def login(
    request: Request,
    body: LoginRequest,
    db: DBSession,
) -> APIResponse[LoginResponse]:
    """用户名+密码登录"""
    service = UserService(db)
    user, access, refresh = await service.authenticate(
        username=body.username,
        password=body.password,
        remember_me=body.remember_me,
    )
    data = LoginResponse(
        access_token=access,
        refresh_token=refresh,
        expires_in=UserService.calc_expires_in(),
        user=UserInfo.model_validate(user),
    )
    return APIResponse(message="登录成功", data=data)


# ===================== 3. 刷新 Token =====================
@router.post(
    "/refresh",
    response_model=APIResponse[RefreshResponse],
    summary="刷新访问令牌",
)
@limiter.limit(settings.RATE_LIMIT_REFRESH)
async def refresh_token(
    request: Request,
    body: RefreshTokenRequest,
) -> APIResponse[RefreshResponse]:
    try:
        payload = decode_token(body.refresh_token, expected_type="refresh")
    except PyJWTError as e:
        raise BadRequestException(f"刷新令牌无效：{e}")

    sub = payload.get("sub")
    if not sub:
        raise BadRequestException("刷新令牌缺少 subject")

    from app.core.security import create_access_token

    access = create_access_token(sub, extra_claims={"role": payload.get("role", "user")})
    data = RefreshResponse(
        access_token=access,
        expires_in=UserService.calc_expires_in(),
    )
    return APIResponse(message="刷新成功", data=data)


# ===================== 4. 用户名可用性检查 =====================
@router.get(
    "/check-availability",
    response_model=APIResponse[dict],
    summary="检查用户名是否已被注册",
)
async def check_availability(
    field: str = Query(..., regex="^username$", description="检查字段（仅支持 username）"),
    value: str = Query(..., min_length=1, max_length=100, description="待检查的值"),
    db: DBSession = None,  # type: ignore
) -> APIResponse[dict]:
    """检查用户名是否可用"""
    val = value.strip()
    if not val:
        raise BadRequestException("值不能为空")

    if len(val) < 3 or len(val) > 50:
        raise BadRequestException("用户名长度需在 3-50 字符之间")
    if not all(c.isalnum() or c == "_" for c in val):
        raise BadRequestException("用户名只能包含字母、数字和下划线")
    if val[0].isdigit():
        raise BadRequestException("用户名不能以数字开头")

    stmt = select(User).where(User.username == val)
    result = await db.execute(stmt)
    exists = result.scalar_one_or_none() is not None

    return APIResponse(
        message="ok",
        data={
            "field": "username",
            "value": val,
            "available": not exists,
        },
    )
