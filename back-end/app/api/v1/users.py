"""用户资料 API 路由"""
from fastapi import APIRouter

from app.api.deps import CurrentUser, DBSession
from app.schemas.common import APIResponse
from app.schemas.user import (
    ChangePasswordRequest,
    UserProfile,
    UserProfileUpdate,
)
from app.services.user_service import UserService


router = APIRouter(prefix="/users", tags=["用户"])


@router.get(
    "/me",
    response_model=APIResponse[UserProfile],
    summary="获取当前用户资料",
)
async def get_me(current_user: CurrentUser) -> APIResponse[UserProfile]:
    profile = UserProfile(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        avatar=current_user.avatar,
        phone=current_user.phone,
        role=current_user.role,
        quota_daily=current_user.quota_daily,
        quota_used=current_user.quota_used,
        created_at=current_user.created_at.isoformat() if current_user.created_at else "",
        last_login_at=current_user.last_login_at.isoformat() if current_user.last_login_at else None,
    )
    return APIResponse(message="获取成功", data=profile)


@router.patch(
    "/me",
    response_model=APIResponse[UserProfile],
    summary="更新当前用户资料",
)
async def update_me(
    body: UserProfileUpdate,
    current_user: CurrentUser,
    db: DBSession,
) -> APIResponse[UserProfile]:
    service = UserService(db)
    user = await service.update_profile(
        user_id=current_user.id,
        username=body.username,
        avatar=body.avatar,
        phone=body.phone,
    )
    profile = UserProfile(
        id=user.id,
        username=user.username,
        email=user.email,
        avatar=user.avatar,
        phone=user.phone,
        role=user.role,
        quota_daily=user.quota_daily,
        quota_used=user.quota_used,
        created_at=user.created_at.isoformat() if user.created_at else "",
        last_login_at=user.last_login_at.isoformat() if user.last_login_at else None,
    )
    return APIResponse(message="更新成功", data=profile)


@router.post(
    "/me/password",
    response_model=APIResponse[None],
    summary="修改密码",
)
async def change_password(
    body: ChangePasswordRequest,
    current_user: CurrentUser,
    db: DBSession,
) -> APIResponse[None]:
    service = UserService(db)
    await service.change_password(
        user_id=current_user.id,
        old_password=body.old_password,
        new_password=body.new_password,
    )
    return APIResponse(message="密码修改成功", data=None)
