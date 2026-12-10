"""
安全模块单元测试（不依赖数据库）
- 密码哈希与校验
- 密码强度校验
- JWT 签发与解析
"""
import time

import pytest

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    validate_password_strength,
    verify_password,
)


class TestPasswordHash:
    def test_hash_and_verify(self) -> None:
        plain = "MySecret123"
        hashed = hash_password(plain)
        assert hashed != plain
        assert hashed.startswith("$2b$")
        assert verify_password(plain, hashed) is True

    def test_wrong_password(self) -> None:
        hashed = hash_password("Correct123")
        assert verify_password("Wrong123", hashed) is False

    def test_invalid_hash_format(self) -> None:
        # 错误的哈希格式不应崩溃
        assert verify_password("any", "not-a-valid-bcrypt-hash") is False

    def test_same_password_different_hash(self) -> None:
        """bcrypt 每次生成的 salt 不同，相同密码哈希也不同（防止彩虹表）"""
        h1 = hash_password("Same123Pass")
        h2 = hash_password("Same123Pass")
        assert h1 != h2
        assert verify_password("Same123Pass", h1)
        assert verify_password("Same123Pass", h2)


class TestPasswordStrength:
    @pytest.mark.parametrize(
        "password,should_pass",
        [
            ("Abc12345", True),            # 8位，含大小写+数字
            ("Aa1!@#$%^&*()", True),       # 复杂密码
            ("MyVeryLongPasswordWith123", True),  # 长密码
            ("abc12345", False),           # 缺大写
            ("ABC12345", False),           # 缺小写
            ("Abcdefgh", False),           # 缺数字
            ("Abc1234", False),            # 不足8位
            ("A" * 33, False),             # 超长
        ],
    )
    def test_strength(self, password: str, should_pass: bool) -> None:
        ok, _ = validate_password_strength(password)
        assert ok is should_pass

    def test_weak_password_messages(self) -> None:
        ok, msg = validate_password_strength("short")
        assert ok is False
        assert "8" in msg

        ok, msg = validate_password_strength("alllower")
        assert ok is False
        assert "大写" in msg


class TestJWT:
    def test_access_token_roundtrip(self) -> None:
        token = create_access_token(42, extra_claims={"role": "admin"})
        payload = decode_token(token, expected_type="access")
        assert payload["sub"] == "42"
        assert payload["type"] == "access"
        assert payload["role"] == "admin"

    def test_refresh_token_roundtrip(self) -> None:
        token = create_refresh_token(100)
        payload = decode_token(token, expected_type="refresh")
        assert payload["sub"] == "100"
        assert payload["type"] == "refresh"

    def test_wrong_type_rejected(self) -> None:
        access = create_access_token(1)
        with pytest.raises(Exception):
            # 用 access token 当 refresh token 解
            decode_token(access, expected_type="refresh")

    def test_invalid_signature_rejected(self) -> None:
        token = create_access_token(1)
        tampered = token[:-4] + "xxxx"
        with pytest.raises(Exception):
            decode_token(tampered)

    def test_token_contains_jti(self) -> None:
        """每个 token 都有唯一 jti（防重放）"""
        t1 = create_access_token(1)
        t2 = create_access_token(1)
        p1 = decode_token(t1)
        p2 = decode_token(t2)
        # 即使 payload 相同，jti 也不同
        assert p1["jti"] != p2["jti"]

    def test_expiration_in_future(self) -> None:
        token = create_access_token(1)
        payload = decode_token(token)
        assert payload["exp"] > int(time.time())
