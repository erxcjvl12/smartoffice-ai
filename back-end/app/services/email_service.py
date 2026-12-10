"""
邮件发送服务

支持多种 backend：
- console：仅打印到日志（开发环境默认）
- smtp：通过 SMTP 发送（生产环境，可对接阿里云邮件推送 / SendGrid / QQ 邮箱等）

为保持轻量，未引入 aiosmtplib 等第三方依赖；生产 SMTP 用标准库 smtplib（同步），
发送时通过 asyncio.to_thread 避免阻塞事件循环。
"""
import asyncio
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import parseaddr

from loguru import logger

from app.core.config import settings


class EmailService:
    """邮件发送"""

    # 邮件模板
    TEMPLATE_REGISTER = "register"
    TEMPLATE_RESET_PASSWORD = "reset_password"
    TEMPLATE_LOGIN = "login"

    @staticmethod
    async def send_verification_code(
        to_email: str,
        code: str,
        purpose: str,
        ttl_seconds: int = 300,
    ) -> bool:
        """
        发送验证码邮件
        返回 True 表示发送成功；开发环境（console backend）总是返回 True
        """
        subject, html = EmailService._render_template(
            purpose=purpose, code=code, ttl_seconds=ttl_seconds
        )

        # 开发环境（默认）：控制台输出
        if settings.MAIL_BACKEND == "console":
            logger.info("=" * 60)
            logger.info(f"📧 [邮件 - 控制台模式]  → {to_email}")
            logger.info(f"   主题：{subject}")
            logger.info(f"   验证码：{code}（{ttl_seconds // 60} 分钟内有效）")
            logger.info(f"   用途：{purpose}")
            logger.info("=" * 60)
            return True

        # SMTP 模式
        try:
            await asyncio.to_thread(
                EmailService._send_smtp,
                to_email=to_email,
                subject=subject,
                html=html,
            )
            return True
        except Exception as e:
            logger.error(f"[邮件] SMTP 发送失败：{e}")
            return False

    @staticmethod
    def _send_smtp(to_email: str, subject: str, html: str) -> None:
        """同步 SMTP 发送（在线程池中执行）"""
        if not settings.MAIL_SMTP_USER or not settings.MAIL_SMTP_PASSWORD:
            raise ValueError("请配置 MAIL_SMTP_USER 和 MAIL_SMTP_PASSWORD（邮箱授权码）")
        sender = parseaddr(settings.MAIL_FROM)[1]
        if not sender:
            raise ValueError("MAIL_FROM 缺少有效发件地址")

        msg = MIMEMultipart("alternative")
        msg["From"] = settings.MAIL_FROM
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.attach(MIMEText(html, "html", "utf-8"))

        context = ssl.create_default_context()
        if settings.MAIL_SMTP_USE_SSL:
            connection = smtplib.SMTP_SSL(
                settings.MAIL_SMTP_HOST, settings.MAIL_SMTP_PORT,
                timeout=10, context=context,
            )
        else:
            connection = smtplib.SMTP(
                settings.MAIL_SMTP_HOST, settings.MAIL_SMTP_PORT, timeout=10,
            )

        with connection as server:
            if not settings.MAIL_SMTP_USE_SSL and settings.MAIL_SMTP_USE_TLS:
                server.starttls(context=context)
            server.login(settings.MAIL_SMTP_USER, settings.MAIL_SMTP_PASSWORD)
            server.sendmail(sender, [to_email], msg.as_string())

    @staticmethod
    def _render_template(
        purpose: str, code: str, ttl_seconds: int
    ) -> tuple[str, str]:
        """
        渲染邮件模板
        返回 (subject, html_body)
        """
        ttl_min = ttl_seconds // 60
        if purpose == "register":
            subject = "【SmartOffice AI】注册验证码"
            title = "欢迎注册 SmartOffice AI"
            hint = "请使用以下验证码完成注册，验证码将在 {} 分钟后过期。".format(ttl_min)
        elif purpose == "reset_password":
            subject = "【SmartOffice AI】密码重置验证码"
            title = "密码重置验证"
            hint = "您正在重置 SmartOffice AI 账号密码，验证码 {} 分钟内有效。".format(
                ttl_min
            )
        elif purpose == "login":
            subject = "【SmartOffice AI】登录验证码"
            title = "登录验证"
            hint = "请使用以下验证码完成登录，验证码 {} 分钟内有效。".format(ttl_min)
        else:
            subject = "【SmartOffice AI】邮箱验证码"
            title = "邮箱验证"
            hint = "您的验证码 {} 分钟内有效，请尽快使用。".format(ttl_min)

        html = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
  body {{
    margin: 0;
    padding: 24px;
    background: #f5f7fb;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif;
  }}
  .container {{
    max-width: 480px;
    margin: 0 auto;
    background: #ffffff;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 4px 20px rgba(0,0,0,0.06);
  }}
  .header {{
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
    color: #ffffff;
    padding: 32px 24px;
    text-align: center;
  }}
  .header h1 {{
    margin: 0;
    font-size: 20px;
    font-weight: 600;
  }}
  .body {{
    padding: 32px 24px;
    color: #1f2937;
    line-height: 1.6;
  }}
  .code-box {{
    margin: 24px 0;
    padding: 20px;
    background: #f5f7fb;
    border-radius: 8px;
    text-align: center;
    font-size: 32px;
    font-weight: 700;
    letter-spacing: 8px;
    color: #6366f1;
    font-family: 'Courier New', monospace;
  }}
  .hint {{
    margin: 16px 0;
    color: #6b7280;
    font-size: 14px;
  }}
  .footer {{
    padding: 16px 24px;
    background: #f5f7fb;
    color: #9ca3af;
    font-size: 12px;
    text-align: center;
  }}
</style>
</head>
<body>
  <div class="container">
    <div class="header">
      <h1>{title}</h1>
    </div>
    <div class="body">
      <p class="hint">{hint}</p>
      <div class="code-box">{code}</div>
      <p class="hint">
        如果这不是您本人的操作，请忽略此邮件。
        请勿将验证码告诉他人，以保障您的账号安全。
      </p>
    </div>
    <div class="footer">
      © SmartOffice AI · 自动发送，请勿回复
    </div>
  </div>
</body>
</html>
"""
        return subject, html
