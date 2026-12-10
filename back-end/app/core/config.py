"""应用配置管理（基于 pydantic-settings）"""
from functools import lru_cache
from pathlib import Path
from typing import List, Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用全局配置"""

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # ===== 应用基础 =====
    APP_NAME: str = "SmartOffice AI"
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    APP_PORT: int = 8000
    APP_HOST: str = "0.0.0.0"

    # ===== 安全 =====
    APP_SECRET_KEY: str = Field(..., min_length=32)
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ===== MySQL =====
    MYSQL_HOST: str = "127.0.0.1"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "root"
    MYSQL_PASSWORD: str = ""
    MYSQL_DATABASE: str = "ai_office_assistant"
    MYSQL_CHARSET: str = "utf8mb4"
    MYSQL_POOL_SIZE: int = 10
    MYSQL_MAX_OVERFLOW: int = 20
    MYSQL_POOL_RECYCLE: int = 3600
    MYSQL_ECHO: bool = False

    # ===== 限流 =====
    RATE_LIMIT_LOGIN: str = "10/minute"
    RATE_LIMIT_REGISTER: str = "5/hour"
    RATE_LIMIT_REFRESH: str = "30/minute"

    # ===== 跨域 =====
    CORS_ORIGINS: str = "http://localhost:5173"

    # ===== 邮件 =====
    MAIL_BACKEND: str = "console"
    MAIL_FROM: str = "noreply@smartoffice.local"
    MAIL_SMTP_HOST: str = "smtp.example.com"
    MAIL_SMTP_PORT: int = 465
    MAIL_SMTP_USE_SSL: bool = False
    MAIL_SMTP_USE_TLS: bool = True
    MAIL_SMTP_USER: str = ""
    MAIL_SMTP_PASSWORD: str = ""

    # ===== 注册流程 =====
    REQUIRE_EMAIL_VERIFICATION: bool = False

    # ===== 验证码限流 =====
    RATE_LIMIT_VERIFICATION_CODE: str = "30/minute"
    RATE_LIMIT_FORGOT_PASSWORD: str = "10/hour"

    # ===== 日志 =====
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"

    # ===== DeepSeek AI =====
    DEEPSEEK_API_KEY: str = Field(default="", repr=False)
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com"
    DEEPSEEK_MODEL: Literal["deepseek-flash", "deepseek-v4-pro"] = "deepseek-flash"
    DEEPSEEK_REASONING_MODEL: Literal["deepseek-flash", "deepseek-v4-pro"] = "deepseek-v4-pro"
    DEEPSEEK_TIMEOUT: float = Field(default=120, gt=0, le=600)
    DEEPSEEK_MAX_RETRIES: int = Field(default=1, ge=0, le=3)
    DEEPSEEK_MAX_TOKENS: int = Field(default=8192, ge=1, le=393216)
    DEEPSEEK_REASONING_EFFORT: Literal["low", "high", "max"] = "high"

    @field_validator("DEEPSEEK_MODEL", "DEEPSEEK_REASONING_MODEL", mode="before")
    @classmethod
    def _migrate_deepseek_model(cls, value: str) -> str:
        # 兼容旧部署配置；发送到官方 API 的始终是当前模型名。
        return {
            "deepseek-chat": "deepseek-flash",
            "deepseek-v3": "deepseek-flash",
            "deepseek-reasoner": "deepseek-v4-pro",
            "deepseek-r1": "deepseek-v4-pro",
        }.get(value.strip(), value.strip())

    # ===== Kimi 文档解析 =====
    # 文件解析与文本提取（不参与对话）
    KIMI_API_KEY: str = ""
    KIMI_BASE_URL: str = "https://api.moonshot.cn/v1"
    KIMI_UPLOAD_TIMEOUT: int = 60  # 秒：文件上传超时
    KIMI_EXTRACT_TIMEOUT: int = 60  # 秒：解析内容拉取超时
    KIMI_MAX_EXTRACT_CHARS: int = 60_000  # 单个文件提取文本上限（≈30k tokens）
    # 支持的文件类型（白名单；其他格式直接拒收）
    KIMI_ALLOWED_EXT: str = (
        "pdf,txt,csv,doc,docx,xls,xlsx,ppt,pptx,md,"
        "html,json,log,"
        "py,js,ts,tsx,java,c,cpp,cxx,cc,cs,go,css,php,"
        "yaml,yml,ini,conf"
    )

    @field_validator("CORS_ORIGINS")
    @classmethod
    def _split_origins(cls, v: str) -> List[str]:
        return [o.strip() for o in v.split(",") if o.strip()]

    @property
    def async_database_url(self) -> str:
        """SQLAlchemy 异步 MySQL 连接 URL（使用 asyncmy 驱动）"""
        return (
            f"mysql+asyncmy://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
            f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DATABASE}"
            f"?charset={self.MYSQL_CHARSET}"
        )

    @property
    def sync_database_url(self) -> str:
        """同步 MySQL 连接 URL（Alembic 迁移用）"""
        return (
            f"mysql+pymysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
            f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DATABASE}"
            f"?charset={self.MYSQL_CHARSET}"
        )

    @property
    def kimi_allowed_ext_list(self) -> List[str]:
        """白名单扩展名列表（小写，已去空）"""
        return [e.strip().lower() for e in self.KIMI_ALLOWED_EXT.split(",") if e.strip()]


@lru_cache
def get_settings() -> Settings:
    """全局单例 Settings"""
    return Settings()


settings = get_settings()
