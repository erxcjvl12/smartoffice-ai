r"""验证 SMTP 登录；可选向指定邮箱发送一封验证码测试邮件。

在 back-end 目录执行：
    .venv\Scripts\python.exe -X utf8 scripts/check_smtp.py
    .venv\Scripts\python.exe -X utf8 scripts/check_smtp.py --send-to your-account@qq.com
"""
import argparse
import asyncio
import secrets
import smtplib
import ssl
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.config import settings
from app.services.email_service import EmailService


def main() -> int:
    parser = argparse.ArgumentParser(description="检查 SMTP；不打印密码或授权码")
    parser.add_argument("--send-to", help="可选：向该地址发送一封测试验证码邮件")
    parser.add_argument("--connection-only", action="store_true", help="仅检查加密连接，不登录、不发送邮件")
    args = parser.parse_args()
    if args.connection_only and args.send_to:
        parser.error("--connection-only 不能与 --send-to 同时使用")
    if settings.MAIL_BACKEND != "smtp":
        print("请先在 .env 设置 MAIL_BACKEND=smtp。")
        return 1
    if not args.connection_only and not (settings.MAIL_SMTP_USER and settings.MAIL_SMTP_PASSWORD):
        print("尚未配置完整邮箱授权码：请填写 .env 的 MAIL_SMTP_PASSWORD。")
        return 1
    try:
        if args.send_to:
            code = str(secrets.randbelow(1_000_000)).zfill(6)
            sent = asyncio.run(EmailService.send_verification_code(args.send_to, code, "login"))
            if not sent:
                print("测试邮件发送失败，请检查授权码及 SMTP 配置。")
                return 1
            print("SMTP 已接受测试邮件，请在收件邮箱查收。此测试码不用于实际登录。")
            return 0
        context = ssl.create_default_context()
        if settings.MAIL_SMTP_USE_SSL:
            connection = smtplib.SMTP_SSL(settings.MAIL_SMTP_HOST, settings.MAIL_SMTP_PORT, timeout=10, context=context)
        else:
            connection = smtplib.SMTP(settings.MAIL_SMTP_HOST, settings.MAIL_SMTP_PORT, timeout=10)
        with connection as server:
            if not settings.MAIL_SMTP_USE_SSL and settings.MAIL_SMTP_USE_TLS:
                server.starttls(context=context)
            if args.connection_only:
                print("SMTP 加密连接正常，尚未验证授权码。")
            else:
                server.login(settings.MAIL_SMTP_USER, settings.MAIL_SMTP_PASSWORD)
                print("SMTP 登录成功。")
    except smtplib.SMTPAuthenticationError as exc:
        print(f"SMTP 认证失败（{exc.smtp_code}），请检查完整授权码及邮箱 SMTP 开关。")
        return 1
    except (OSError, smtplib.SMTPException) as exc:
        print(f"SMTP 连接失败：{type(exc).__name__}。")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
