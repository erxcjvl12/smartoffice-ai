"""自定义业务异常体系"""
from typing import Any, Dict, Optional


class BizException(Exception):
    """业务异常基类"""

    code: int = 500
    status_code: int = 500
    error_code: str = "INTERNAL_ERROR"

    def __init__(
        self,
        message: str,
        *,
        code: Optional[int] = None,
        status_code: Optional[int] = None,
        error_code: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        if code is not None:
            self.code = code
        if status_code is not None:
            self.status_code = status_code
        if error_code is not None:
            self.error_code = error_code
        self.details = details or {}
        super().__init__(message)


# ===== 4xx 客户端错误 =====

class BadRequestException(BizException):
    code = 400
    status_code = 400
    error_code = "BAD_REQUEST"


class ValidationException(BizException):
    code = 400
    status_code = 422
    error_code = "VALIDATION_ERROR"


class UnauthorizedException(BizException):
    code = 401
    status_code = 401
    error_code = "UNAUTHORIZED"


class TokenExpiredException(UnauthorizedException):
    error_code = "TOKEN_EXPIRED"


class TokenInvalidException(UnauthorizedException):
    error_code = "TOKEN_INVALID"


class ForbiddenException(BizException):
    code = 403
    status_code = 403
    error_code = "FORBIDDEN"


class NotFoundException(BizException):
    code = 404
    status_code = 404
    error_code = "NOT_FOUND"


class ConflictException(BizException):
    """资源冲突（如邮箱已注册）"""

    code = 409
    status_code = 409
    error_code = "CONFLICT"


class RateLimitException(BizException):
    code = 429
    status_code = 429
    error_code = "RATE_LIMIT_EXCEEDED"


# ===== 业务模块错误 =====

class UserNotFoundException(NotFoundException):
    error_code = "USER_NOT_FOUND"


class UserExistsException(ConflictException):
    error_code = "USER_EXISTS"


class InvalidCredentialsException(UnauthorizedException):
    error_code = "INVALID_CREDENTIALS"


class AccountDisabledException(ForbiddenException):
    error_code = "ACCOUNT_DISABLED"


# ===== 5xx 服务器错误 =====

class DatabaseException(BizException):
    code = 500
    status_code = 500
    error_code = "DATABASE_ERROR"


class ServiceUnavailableException(BizException):
    code = 503
    status_code = 503
    error_code = "SERVICE_UNAVAILABLE"
