"""用户业务逻辑层（注册、登录、查询）—— 简化版：基于用户名"""
from datetime import datetime
from typing import Optional

from loguru import logger
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import (
    AccountDisabledException,
    DatabaseException,
    InvalidCredentialsException,
    UserExistsException,
    UserNotFoundException,
)
from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    validate_password_strength,
    verify_password,
)
from app.models.user import User


# ===================== 占位邮箱（注册时自动填入，便于兼容旧逻辑） =====================
PLACEHOLDER_EMAIL_DOMAIN = "noemail.local"


def _build_placeholder_email(username: str) -> str:
    """根据用户名生成占位邮箱，保证 User.email 唯一约束不冲突"""
    return f"{username}@{PLACEHOLDER_EMAIL_DOMAIN}"


class UserService:
    """用户相关业务逻辑封装"""

    def __init__(self, db: AsyncSession):
        self.db = db

    # ===================== 查询 =====================

    async def get_by_id(self, user_id: int) -> User:
        """根据 ID 查询用户（不存在则抛 404）"""
        user = await self.db.get(User, user_id)
        if not user:
            raise UserNotFoundException(f"用户 ID {user_id} 不存在")
        return user

    async def get_by_email(self, email: str) -> Optional[User]:
        """根据邮箱查询（不存在返回 None）—— 仅在旧数据兼容时使用"""
        stmt = select(User).where(User.email == email.lower())
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_username(self, username: str) -> Optional[User]:
        """根据用户名查询"""
        stmt = select(User).where(User.username == username)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def exists(
        self,
        email: Optional[str] = None,
        username: Optional[str] = None,
    ) -> bool:
        """检查邮箱或用户名是否已被注册"""
        if not email and not username:
            return False
        conditions = []
        if email:
            conditions.append(User.email == email.lower())
        if username:
            conditions.append(User.username == username)
        stmt = select(User.id).where(or_(*conditions))
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none() is not None

    # ===================== 注册 =====================

    async def register(
        self,
        username: str,
        password: str,
    ) -> tuple[User, str, str]:
        """
        注册新用户（仅用户名 + 密码）
        返回 (user, access_token, refresh_token)
        """
        # 1) 密码强度校验
        ok, msg = validate_password_strength(password)
        if not ok:
            raise UserExistsException(msg)  # 复用 4xx 业务异常

        # 2) 用户名唯一性预检
        if await self.get_by_username(username):
            raise UserExistsException(
                "该用户名已被占用", details={"duplicate_field": "username"}
            )

        # 3) 创建用户（哈希密码 + 自动填入占位邮箱）
        placeholder_email = _build_placeholder_email(username)
        user = User(
            username=username,
            email=placeholder_email,
            password_hash=hash_password(password),
            status=1,
            role="user",
        )
        self.db.add(user)

        try:
            await self.db.flush()
        except IntegrityError as e:
            await self.db.rollback()
            # 并发情况下唯一索引兜底
            logger.warning(f"注册并发冲突：{e.orig}")
            raise UserExistsException("该用户名已被占用", duplicate_field="username")

        # 4) 签发 Token
        access = create_access_token(user.id, extra_claims={"role": user.role})
        refresh = create_refresh_token(user.id)
        return user, access, refresh

    # ===================== 登录 =====================

    async def authenticate(
        self,
        username: str,
        password: str,
        remember_me: bool = False,
    ) -> tuple[User, str, str]:
        """
        用户名 + 密码登录
        返回 (user, access_token, refresh_token)
        失败时统一抛 InvalidCredentialsException（避免用户名枚举）
        """
        user = await self.get_by_username(username)
        if not user:
            # 不暴露"用户名不存在"细节，防止枚举
            raise InvalidCredentialsException("用户名或密码错误")

        # 校验密码
        if not verify_password(password, user.password_hash):
            raise InvalidCredentialsException("用户名或密码错误")

        # 账户状态
        if user.status != 1:
            raise AccountDisabledException("账户已被禁用，请联系管理员")

        # 更新最后登录时间
        user.last_login_at = datetime.utcnow()
        await self.db.flush()

        # 签发 Token（remember_me 影响 refresh 过期时长）
        if remember_me:
            # 已在 .env 中配置为 7 天，如需更长可动态调整
            pass

        access = create_access_token(user.id, extra_claims={"role": user.role})
        refresh = create_refresh_token(user.id)
        return user, access, refresh

    # ===================== 资料更新 =====================

    async def update_profile(
        self,
        user_id: int,
        username: Optional[str] = None,
        avatar: Optional[str] = None,
        phone: Optional[str] = None,
    ) -> User:
        """更新用户资料"""
        user = await self.get_by_id(user_id)
        if username and username != user.username:
            if await self.get_by_username(username):
                raise UserExistsException(
                    "该用户名已被占用", details={"duplicate_field": "username"}
                )
            user.username = username
        if avatar is not None:
            user.avatar = avatar
        if phone is not None:
            user.phone = phone
        try:
            await self.db.flush()
        except IntegrityError as e:
            await self.db.rollback()
            raise DatabaseException(f"更新失败：{e.orig}")
        return user

    async def change_password(
        self,
        user_id: int,
        old_password: str,
        new_password: str,
    ) -> None:
        """修改密码（需要先验证旧密码）"""
        user = await self.get_by_id(user_id)
        if not verify_password(old_password, user.password_hash):
            raise InvalidCredentialsException("当前密码错误")
        ok, msg = validate_password_strength(new_password)
        if not ok:
            raise UserExistsException(msg)
        if old_password == new_password:
            raise UserExistsException("新密码不能与旧密码相同")
        user.password_hash = hash_password(new_password)
        await self.db.flush()

    # ===================== 辅助 =====================

    @staticmethod
    def calc_expires_in() -> int:
        """Token 过期秒数（与配置同步）"""
        return settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
