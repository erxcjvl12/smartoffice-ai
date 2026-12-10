"""
邮箱域名校验器单元测试
"""
import pytest

from app.utils.email_validator import (
    extract_domain,
    get_email_provider,
    is_disposable_email,
    is_mainstream_email,
    is_valid_email_format,
)


class TestExtractDomain:
    @pytest.mark.parametrize(
        "email,expected",
        [
            ("user@gmail.com", "gmail.com"),
            ("USER@GMAIL.COM", "gmail.com"),        # 大写转小写
            ("user.name+tag@outlook.com", "outlook.com"),
            ("  user@qq.com  ", "qq.com"),          # 去除空白
            ("invalid", ""),                         # 无 @ 符号
            ("", ""),                                # 空字符串
        ],
    )
    def test_extract_domain(self, email: str, expected: str) -> None:
        assert extract_domain(email) == expected


class TestMainstreamEmail:
    @pytest.mark.parametrize(
        "email",
        [
            "user@gmail.com",
            "alice@outlook.com",
            "bob@qq.com",
            "tom@163.com",
            "lily@126.com",
            "jack@icloud.com",
            "rose@yahoo.com",
            "mike@hotmail.com",
            "sara@foxmail.com",
        ],
    )
    def test_mainstream_providers(self, email: str) -> None:
        assert is_mainstream_email(email) is True

    @pytest.mark.parametrize(
        "email",
        [
            "user@example.com",       # 通用示例
            "admin@company.cn",       # 企业邮箱（默认放行）
            "test@unknown-domain.io", # 未知域名
        ],
    )
    def test_non_mainstream_providers(self, email: str) -> None:
        # 非白名单默认放行（不阻止注册）
        assert is_mainstream_email(email) is False


class TestDisposableEmail:
    @pytest.mark.parametrize(
        "email",
        [
            "spam@tempmail.com",
            "trash@mailinator.com",
            "temp@10minutemail.com",
            "throw@guerrillamail.com",
        ],
    )
    def test_disposable_blocked(self, email: str) -> None:
        assert is_disposable_email(email) is True

    @pytest.mark.parametrize(
        "email",
        [
            "user@gmail.com",
            "user@qq.com",
            "user@163.com",
        ],
    )
    def test_normal_email_allowed(self, email: str) -> None:
        assert is_disposable_email(email) is False


class TestEmailFormat:
    @pytest.mark.parametrize(
        "email",
        [
            "user@gmail.com",
            "user.name+tag@outlook.com",
            "alice_123@163.com",
            "admin@company.co.uk",
        ],
    )
    def test_valid_formats(self, email: str) -> None:
        assert is_valid_email_format(email) is True

    @pytest.mark.parametrize(
        "email",
        [
            "invalid",
            "@gmail.com",
            "user@",
            "user@.com",
            "user gmail.com",
            "",
        ],
    )
    def test_invalid_formats(self, email: str) -> None:
        assert is_valid_email_format(email) is False


class TestGetProvider:
    @pytest.mark.parametrize(
        "email,expected",
        [
            ("user@gmail.com", "Gmail"),
            ("user@outlook.com", "Outlook"),
            ("user@qq.com", "QQ邮箱"),
            ("user@163.com", "163邮箱"),
            ("user@126.com", "126邮箱"),
            ("user@icloud.com", "iCloud"),
            ("user@yahoo.com", "Yahoo"),
        ],
    )
    def test_provider_name(self, email: str, expected: str) -> None:
        assert get_email_provider(email) == expected

    def test_unknown_domain(self) -> None:
        assert get_email_provider("user@custom-domain.com") == "custom-domain.com"
