"""
认证模块集成测试（简化版：基于用户名+密码）
- 注册成功
- 注册失败：用户名重复、密码强度不足
- 登录成功 / 失败
- Token 刷新
- 当前用户查询
- 修改密码
"""
import pytest
from httpx import AsyncClient


# ===================== Fixtures =====================
@pytest.fixture
def valid_user_payload():
    return {
        "username": "test_user",
        "password": "Test1234Pass",
    }


# ===================== 注册 =====================
@pytest.mark.asyncio
async def test_register_success(client: AsyncClient, valid_user_payload):
    resp = await client.post("/api/v1/auth/register", json=valid_user_payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["code"] == 201
    assert "access_token" in data["data"]
    assert "refresh_token" in data["data"]
    assert data["data"]["user_id"] > 0
    assert data["data"]["username"] == "test_user"


@pytest.mark.asyncio
async def test_register_duplicate_username(client: AsyncClient, valid_user_payload):
    await client.post("/api/v1/auth/register", json=valid_user_payload)
    resp = await client.post(
        "/api/v1/auth/register",
        json={**valid_user_payload, "username": "test_user"},
    )
    assert resp.status_code == 409
    assert "用户名已被占用" in resp.json()["message"]


@pytest.mark.asyncio
async def test_register_weak_password(client: AsyncClient, valid_user_payload):
    resp = await client.post(
        "/api/v1/auth/register",
        json={**valid_user_payload, "password": "weak"},
    )
    # Pydantic v2: min_length=8 拦截
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_register_short_username(client: AsyncClient, valid_user_payload):
    resp = await client.post(
        "/api/v1/auth/register",
        json={**valid_user_payload, "username": "ab"},
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_register_username_starts_with_digit(client: AsyncClient, valid_user_payload):
    resp = await client.post(
        "/api/v1/auth/register",
        json={**valid_user_payload, "username": "123abc"},
    )
    # Pydantic v2: 字段校验失败
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_register_invalid_username_chars(client: AsyncClient, valid_user_payload):
    resp = await client.post(
        "/api/v1/auth/register",
        json={**valid_user_payload, "username": "bad name!"},
    )
    assert resp.status_code == 422


# ===================== 密码强度校验 =====================
@pytest.mark.asyncio
async def test_register_password_no_uppercase(client: AsyncClient, valid_user_payload):
    resp = await client.post(
        "/api/v1/auth/register",
        json={**valid_user_payload, "password": "abcdefgh1"},
    )
    assert resp.status_code == 400
    assert "大写" in resp.json()["message"]


@pytest.mark.asyncio
async def test_register_password_no_lowercase(client: AsyncClient, valid_user_payload):
    resp = await client.post(
        "/api/v1/auth/register",
        json={**valid_user_payload, "password": "ABCDEFGH1"},
    )
    assert resp.status_code == 400
    assert "小写" in resp.json()["message"]


@pytest.mark.asyncio
async def test_register_password_no_digit(client: AsyncClient, valid_user_payload):
    resp = await client.post(
        "/api/v1/auth/register",
        json={**valid_user_payload, "password": "Abcdefghi"},
    )
    assert resp.status_code == 400
    assert "数字" in resp.json()["message"]


# ===================== 登录 =====================
@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, valid_user_payload):
    await client.post("/api/v1/auth/register", json=valid_user_payload)
    resp = await client.post(
        "/api/v1/auth/login",
        json={"username": valid_user_payload["username"], "password": valid_user_payload["password"]},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data["data"]
    assert data["data"]["user"]["username"] == "test_user"


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient, valid_user_payload):
    await client.post("/api/v1/auth/register", json=valid_user_payload)
    resp = await client.post(
        "/api/v1/auth/login",
        json={"username": valid_user_payload["username"], "password": "WrongPass1234"},
    )
    # 统一错误：避免用户名枚举
    assert resp.status_code == 401
    assert "用户名或密码错误" in resp.json()["message"]


@pytest.mark.asyncio
async def test_login_user_not_exists(client: AsyncClient):
    resp = await client.post(
        "/api/v1/auth/login",
        json={"username": "nonexist_user", "password": "Any1234Pass"},
    )
    # 统一错误信息
    assert resp.status_code == 401
    assert "用户名或密码错误" in resp.json()["message"]


# ===================== Token 刷新 =====================
@pytest.mark.asyncio
async def test_refresh_token_success(client: AsyncClient, valid_user_payload):
    reg = await client.post("/api/v1/auth/register", json=valid_user_payload)
    refresh = reg.json()["data"]["refresh_token"]
    resp = await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert resp.status_code == 200
    assert "access_token" in resp.json()["data"]


@pytest.mark.asyncio
async def test_refresh_token_invalid(client: AsyncClient):
    resp = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": "invalid.token.here"},
    )
    assert resp.status_code in (400, 401)


# ===================== 当前用户 =====================
@pytest.mark.asyncio
async def test_get_me_without_token(client: AsyncClient):
    resp = await client.get("/api/v1/users/me")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_get_me_with_token(client: AsyncClient, valid_user_payload):
    reg = await client.post("/api/v1/auth/register", json=valid_user_payload)
    token = reg.json()["data"]["access_token"]
    resp = await client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["username"] == "test_user"
    # 简化版下 email 字段为占位符
    assert resp.json()["data"]["email"] == "test_user@noemail.local"


# ===================== 修改密码 =====================
@pytest.mark.asyncio
async def test_change_password_success(client: AsyncClient, valid_user_payload):
    reg = await client.post("/api/v1/auth/register", json=valid_user_payload)
    token = reg.json()["data"]["access_token"]
    resp = await client.post(
        "/api/v1/users/me/password",
        headers={"Authorization": f"Bearer {token}"},
        json={"old_password": valid_user_payload["password"], "new_password": "NewPass1234"},
    )
    assert resp.status_code == 200
    # 旧密码登录失败
    fail = await client.post(
        "/api/v1/auth/login",
        json={"username": valid_user_payload["username"], "password": valid_user_payload["password"]},
    )
    assert fail.status_code == 401
    # 新密码登录成功
    ok = await client.post(
        "/api/v1/auth/login",
        json={"username": valid_user_payload["username"], "password": "NewPass1234"},
    )
    assert ok.status_code == 200


# ===================== 健康检查 =====================
@pytest.mark.asyncio
async def test_health(client: AsyncClient):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "healthy"
