"""
验证码业务逻辑层
- 生成 6 位数字验证码
- 通过 bcrypt 哈希后存储
- 校验时用恒定时间比较
- 消费后标记为已使用
"""
import secrets
from datetime import datetime, timedelta
from typing import Optional

from loguru import logger
from sqlalchemy import and_, desc, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BadRequestException, BizException
from app.core.security import hash_password, verify_password
from app.models.email_verification import EmailVerification


class CodeInvalidException(BizException):
    """验证码无效或已过期"""
    code = 400
    status_code = 400
    error_code = "CODE_INVALID"


class CodeTooManyAttemptsException(BizException):
    """验证码尝试次数超限"""
    code = 429
    status_code = 429
    error_code = "CODE_TOO_MANY_ATTEMPTS"


class VerificationService:
    """验证码业务封装"""

    # 单条验证码有效期（与 .env 一致，便于覆盖）
    CODE_TTL_SECONDS = 300  # 5 分钟
    # 同一邮箱 + 用途：两次发送最小间隔（防刷）
    RESEND_COOLDOWN_SECONDS = 60
    # 同一邮箱每小时最大发送次数
    MAX_PER_HOUR = 10
    # 校验失败最大次数（超过后即便正确也拒绝）
    MAX_ATTEMPTS = 5
    # 验证码长度
    CODE_LENGTH = 6

    def __init__(self, db: AsyncSession):
        self.db = db

    # ===================== 工具：生成验证码 =====================

    @classmethod
    def _generate_code(cls) -> str:
        """
        生成 6 位数字验证码
        - 使用 secrets 模块保证随机性（密码学安全）
        - 前导 0 保留
        """
        # secrets.randbelow(10**6) 会少 1，所以 +1 后取末 6 位
        n = secrets.randbelow(10 ** cls.CODE_LENGTH)
        return str(n).zfill(cls.CODE_LENGTH)

    # ===================== 业务：创建验证码 =====================

    async def create_verification(
        self,
        email: str,
        purpose: str,
        ip_address: Optional[str] = None,
    ) -> str:
        """
        创建一条验证码记录
        返回明文验证码（仅返回一次，后续不存明文）

        步骤：
        1) 限流：60 秒冷却 + 每小时 10 次
        2) 失效该邮箱+用途的旧验证码（标记为已使用，避免累积）
        3) 生成新验证码、哈希、入库
        4) 返回明文供调用方发送邮件
        """
        email = email.lower().strip()

        # 1) 限流：最近一条未过期记录 → 冷却检查
        latest = await self._get_latest(email, purpose)
        if latest and not latest.is_expired:
            elapsed = (datetime.utcnow() - latest.created_at).total_seconds()
            if elapsed < self.RESEND_COOLDOWN_SECONDS:
                wait = int(self.RESEND_COOLDOWN_SECONDS - elapsed)
                raise BadRequestException(
                    f"请求过于频繁，请 {wait} 秒后再试"
                )

        # 2) 限流：每小时上限
        recent_count = await self._count_recent(email, purpose, minutes=60)
        if recent_count >= self.MAX_PER_HOUR:
            raise BadRequestException(
                f"发送次数超限（每小时最多 {self.MAX_PER_HOUR} 次），请稍后再试"
            )

        # 3) 使旧记录失效（避免同一邮箱存在多个有效验证码）
        await self._invalidate_previous(email, purpose)

        # 4) 生成新验证码
        code = self._generate_code()
        code_hash = hash_password(code)
        expires_at = datetime.utcnow() + timedelta(seconds=self.CODE_TTL_SECONDS)

        record = EmailVerification(
            email=email,
            code_hash=code_hash,
            purpose=purpose,
            expires_at=expires_at,
            used=0,
            attempts=0,
            ip_address=ip_address,
        )
        self.db.add(record)
        await self.db.flush()
        logger.info(
            f"[验证码] 生成成功 email={email} purpose={purpose} "
            f"expires_at={expires_at.isoformat()}"
        )
        return code

    # ===================== 业务：校验验证码 =====================

    async def verify_and_consume(
        self,
        email: str,
        code: str,
        purpose: str,
    ) -> bool:
        """
        校验并消费验证码
        - 校验通过后立即标记为已使用（一次性）
        - 失败时增加 attempts 计数，超过上限后即便再次尝试也拒绝
        返回 True 表示通过；False 或抛异常表示未通过
        """
        email = email.lower().strip()
        if not code or not code.isdigit() or len(code) != self.CODE_LENGTH:
            raise CodeInvalidException("验证码格式不正确")

        record = await self._get_latest_active(email, purpose)
        if not record:
            raise CodeInvalidException("验证码无效或已过期，请重新获取")

        # 已超出尝试次数
        if record.attempts >= self.MAX_ATTEMPTS:
            raise CodeTooManyAttemptsException(
                "验证码尝试次数过多，请重新获取"
            )

        # 验证哈希
        ok = verify_password(code, record.code_hash)
        if not ok:
            # 增加失败次数
            record.attempts += 1
            await self.db.flush()
            remaining = self.MAX_ATTEMPTS - record.attempts
            if remaining <= 0:
                raise CodeTooManyAttemptsException(
                    "验证码尝试次数过多，已失效，请重新获取"
                )
            raise CodeInvalidException(
                f"验证码错误，还可尝试 {remaining} 次"
            )

        # 校验通过：标记已使用
        record.used = 1
        await self.db.flush()
        logger.info(
            f"[验证码] 校验通过 email={email} purpose={purpose} id={record.id}"
        )
        return True

    # ===================== 内部查询 =====================

    async def _get_latest(
        self, email: str, purpose: str
    ) -> Optional[EmailVerification]:
        """取该邮箱+用途的最新一条记录（不限状态）"""
        stmt = (
            select(EmailVerification)
            .where(
                and_(
                    EmailVerification.email == email,
                    EmailVerification.purpose == purpose,
                )
            )
            .order_by(desc(EmailVerification.created_at))
            .limit(1)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def _get_latest_active(
        self, email: str, purpose: str
    ) -> Optional[EmailVerification]:
        """取最新一条仍可用的记录（未使用 + 未过期）"""
        stmt = (
            select(EmailVerification)
            .where(
                and_(
                    EmailVerification.email == email,
                    EmailVerification.purpose == purpose,
                    EmailVerification.used == 0,
                )
            )
            .order_by(desc(EmailVerification.created_at))
            .limit(1)
        )
        result = await self.db.execute(stmt)
        record = result.scalar_one_or_none()
        if record and record.is_expired:
            return None
        return record

    async def _count_recent(
        self, email: str, purpose: str, minutes: int
    ) -> int:
        """统计最近 N 分钟内发送次数"""
        threshold = datetime.utcnow() - timedelta(minutes=minutes)
        stmt = select(EmailVerification.id).where(
            and_(
                EmailVerification.email == email,
                EmailVerification.purpose == purpose,
                EmailVerification.created_at >= threshold,
            )
        )
        result = await self.db.execute(stmt)
        return len(result.all())

    async def _invalidate_previous(self, email: str, purpose: str) -> None:
        """将该邮箱+用途的所有未使用记录标记为已使用（失效）"""
        stmt = (
            update(EmailVerification)
            .where(
                and_(
                    EmailVerification.email == email,
                    EmailVerification.purpose == purpose,
                    EmailVerification.used == 0,
                )
            )
            .values(used=1)
        )
        await self.db.execute(stmt)
