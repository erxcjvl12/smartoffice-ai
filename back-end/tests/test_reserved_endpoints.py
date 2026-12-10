"""
预留接口测试
- 验证码 / 忘记密码 / 重置密码：当前应返回 501
- Schema 校验：参数格式错误应返回 422
- 验证后续接入时接口路径不会变（前端可安全对接）
"""
import pytest
from httpx import AsyncClient


class TestReservedEndpoints:
    """预留接口：当前全部返回 501 NOT_IMPLEMENTED"""

    @pytest.mark.asyncio
    async def test_verification_code_returns_501(self, client: AsyncClient) -> None:
        resp = await client.post(
            "/api/v1/auth/verification-code",
            json={"email": "test@example.com", "purpose": "register"},
        )
        assert resp.status_code == 501
        data = resp.json()
        assert "开发中" in data["message"]

    @pytest.mark.asyncio
    async def test_forgot_password_returns_501(self, client: AsyncClient) -> None:
        resp = await client.post(
            "/api/v1/auth/forgot-password",
            json={"email": "test@example.com"},
        )
        assert resp.status_code == 501
        data = resp.json()
        assert "开发中" in data["message"]

    @pytest.mark.asyncio
    async def test_reset_password_returns_501(self, client: AsyncClient) -> None:
        resp = await client.post(
            "/api/v1/auth/reset-password",
            json={
                "email": "test@example.com",
                "verification_code": "123456",
                "new_password": "NewPass1234",
            },
        )
        assert resp.status_code == 501


class TestReservedSchemas:
    """预留接口 Schema 校验（即便未实现，参数格式仍应严格校验）"""

    @pytest.mark.asyncio
    async def test_verification_code_invalid_purpose(self, client: AsyncClient) -> None:
        resp = await client.post(
            "/api/v1/auth/verification-code",
            json={"email": "test@example.com", "purpose": "invalid_purpose"},
        )
        # Pydantic 拦截，422
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_verification_code_invalid_email(self, client: AsyncClient) -> None:
        resp = await client.post(
            "/api/v1/auth/verification-code",
            json={"email": "not-an-email", "purpose": "register"},
        )
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_reset_password_short_code(self, client: AsyncClient) -> None:
        resp = await client.post(
            "/api/v1/auth/reset-password",
            json={
                "email": "test@example.com",
                "verification_code": "12",  # 不足 4 位
                "new_password": "NewPass1234",
            },
        )
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_reset_password_weak_password(self, client: AsyncClient) -> None:
        resp = await client.post(
            "/api/v1/auth/reset-password",
            json={
                "email": "test@example.com",
                "verification_code": "123456",
                "new_password": "weak",  # 不足 8 位
            },
        )
        assert resp.status_code == 422
