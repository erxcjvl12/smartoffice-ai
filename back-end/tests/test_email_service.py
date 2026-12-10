"""邮件传输回归测试；不连接外部邮箱，不依赖数据库。"""
import smtplib
import ssl
from email import message_from_string
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.core.config import settings
from app.services.email_service import EmailService


@pytest.fixture
def smtp_config(monkeypatch):
    for key, value in {
        "MAIL_BACKEND": "smtp",
        "MAIL_FROM": "SmartOffice AI <sender@qq.com>",
        "MAIL_SMTP_HOST": "smtp.qq.com",
        "MAIL_SMTP_PORT": 465,
        "MAIL_SMTP_USE_SSL": True,
        "MAIL_SMTP_USE_TLS": False,
        "MAIL_SMTP_USER": "sender@qq.com",
        "MAIL_SMTP_PASSWORD": "test-only-password",
    }.items():
        monkeypatch.setattr(settings, key, value)


@pytest.mark.parametrize("implicit_ssl", [True, False])
def test_encrypted_delivery(monkeypatch, smtp_config, implicit_ssl):
    monkeypatch.setattr(settings, "MAIL_SMTP_USE_SSL", implicit_ssl)
    monkeypatch.setattr(settings, "MAIL_SMTP_USE_TLS", not implicit_ssl)
    monkeypatch.setattr(settings, "MAIL_SMTP_PORT", 465 if implicit_ssl else 587)
    ssl_client = MagicMock()
    starttls_client = MagicMock()
    monkeypatch.setattr(smtplib, "SMTP_SSL", ssl_client)
    monkeypatch.setattr(smtplib, "SMTP", starttls_client)

    EmailService._send_smtp("recipient@qq.com", "邮箱验证码", "<p>123456</p>")

    factory = ssl_client if implicit_ssl else starttls_client
    other_factory = starttls_client if implicit_ssl else ssl_client
    other_factory.assert_not_called()
    server = factory.return_value.__enter__.return_value
    server.login.assert_called_once_with("sender@qq.com", "test-only-password")
    if implicit_ssl:
        server.starttls.assert_not_called()
        context = factory.call_args.kwargs["context"]
    else:
        context = server.starttls.call_args.kwargs["context"]
    assert context.check_hostname
    assert context.verify_mode == ssl.CERT_REQUIRED

    sender, recipients, raw_message = server.sendmail.call_args.args
    assert sender == "sender@qq.com"
    assert recipients == ["recipient@qq.com"]
    message = message_from_string(raw_message)
    assert message["From"] == "SmartOffice AI <sender@qq.com>"
    assert message.get_payload()[0].get_payload(decode=True).decode("utf-8") == "<p>123456</p>"


def test_missing_authorization_code_does_not_connect(monkeypatch, smtp_config):
    monkeypatch.setattr(settings, "MAIL_SMTP_PASSWORD", "")
    factory = MagicMock()
    monkeypatch.setattr(smtplib, "SMTP_SSL", factory)
    with pytest.raises(ValueError, match="MAIL_SMTP_PASSWORD"):
        EmailService._send_smtp("recipient@qq.com", "test", "test")
    factory.assert_not_called()


@pytest.mark.asyncio
async def test_smtp_failure_is_reported(monkeypatch, smtp_config):
    sender = MagicMock(side_effect=smtplib.SMTPAuthenticationError(535, b"Auth failed"))
    monkeypatch.setattr(EmailService, "_send_smtp", sender)
    assert not await EmailService.send_verification_code("recipient@qq.com", "123456", "register")


@pytest.mark.asyncio
async def test_console_mode_does_not_send(monkeypatch):
    monkeypatch.setattr(settings, "MAIL_BACKEND", "console")
    sender = MagicMock()
    monkeypatch.setattr(EmailService, "_send_smtp", sender)
    assert await EmailService.send_verification_code("recipient@qq.com", "123456", "register")
    sender.assert_not_called()


@pytest.mark.asyncio
@pytest.mark.parametrize("endpoint", ["verification-code", "forgot-password"])
@pytest.mark.parametrize("delivered", [False, True])
async def test_api_reports_actual_delivery(monkeypatch, client, endpoint, delivered):
    from app.api.v1 import auth_extra
    from app.db.session import get_db
    from app.main import app

    async def fake_db():
        yield AsyncMock()

    monkeypatch.setattr(auth_extra.UserService, "get_by_email", AsyncMock(return_value=object()))
    monkeypatch.setattr(auth_extra.VerificationService, "create_verification", AsyncMock(return_value="123456"))
    sender = AsyncMock(return_value=delivered)
    monkeypatch.setattr(EmailService, "send_verification_code", sender)
    app.dependency_overrides[get_db] = fake_db
    try:
        body = {"email": "recipient@qq.com"}
        if endpoint == "verification-code":
            body["purpose"] = "login"
        response = await client.post(f"/api/v1/auth/{endpoint}", json=body)
    finally:
        app.dependency_overrides.pop(get_db, None)
    sender.assert_awaited_once()
    assert response.status_code == (200 if delivered else 400)
    if delivered:
        assert response.json()["data"]["sent"] is True
    else:
        assert "邮件发送失败" in response.json()["message"]
