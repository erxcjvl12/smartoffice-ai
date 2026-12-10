"""
邮箱校验工具
- 主流邮箱服务提供商白名单（Gmail / Outlook / QQ / 163 / 126 / 新浪 / 阿里 / 雅虎 / iCloud / Hotmail 等）
- 黑白名单策略：默认放行主流域名 + 可配置黑名单（防垃圾注册）
- 不在白名单的域名给出友好提示，但默认放行（避免误伤企业内部邮箱）
"""
import re
from typing import FrozenSet


# ===================== 主流邮箱域名白名单 =====================
# 来源：依据各邮箱服务商公开文档，主流个人/企业邮箱域
MAINSTREAM_DOMAINS: FrozenSet[str] = frozenset({
    # Google
    "gmail.com",
    "googlemail.com",
    # Microsoft
    "outlook.com",
    "hotmail.com",
    "live.com",
    "msn.com",
    "outlook.cn",
    # Yahoo
    "yahoo.com",
    "yahoo.com.cn",
    "yahoo.cn",
    "ymail.com",
    "rocketmail.com",
    # Apple
    "icloud.com",
    "me.com",
    "mac.com",
    # 国内主流
    "qq.com",
    "vip.qq.com",
    "foxmail.com",
    "163.com",
    "126.com",
    "yeah.net",
    "sina.com",
    "sina.cn",
    "sohu.com",
    "139.com",
    "189.cn",
    # 企业办公
    "aliyun.com",
    "qq.com",
    "exmail.qq.com",  # 腾讯企业邮箱
    # 其他
    "aol.com",
    "protonmail.com",
    "proton.me",
    "zoho.com",
    "mail.ru",
    "yandex.com",
    "yandex.ru",
})


# ===================== 可疑/一次性邮箱黑名单 =====================
# 阻止明显的一次性邮箱服务（防垃圾注册）
DISPOSABLE_DOMAINS: FrozenSet[str] = frozenset({
    "tempmail.com",
    "guerrillamail.com",
    "10minutemail.com",
    "mailinator.com",
    "yopmail.com",
    "trashmail.com",
    "throwawaymail.com",
    "fakeinbox.com",
    "dispostable.com",
    "maildrop.cc",
    "temp-mail.org",
    "getnada.com",
})


# 邮箱基本格式正则（最终由 EmailStr 校验，此处仅作辅助）
_EMAIL_FORMAT = re.compile(
    r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
)


def extract_domain(email: str) -> str:
    """提取邮箱域名（小写）"""
    if "@" not in email:
        return ""
    return email.rsplit("@", 1)[-1].lower().strip()


def is_mainstream_email(email: str) -> bool:
    """是否为主流邮箱服务商的域名"""
    return extract_domain(email) in MAINSTREAM_DOMAINS


def is_disposable_email(email: str) -> bool:
    """是否为一次性/垃圾邮箱（建议拒绝注册）"""
    return extract_domain(email) in DISPOSABLE_DOMAINS


def is_valid_email_format(email: str) -> bool:
    """邮箱格式粗校验（不替代 EmailStr，仅作辅助）"""
    return bool(_EMAIL_FORMAT.match(email))


def get_email_provider(email: str) -> str:
    """获取邮箱服务商名称（用于返回给前端做 UI 提示）"""
    domain = extract_domain(email)
    provider_map = {
        "gmail.com": "Gmail",
        "googlemail.com": "Gmail",
        "outlook.com": "Outlook",
        "hotmail.com": "Outlook",
        "live.com": "Outlook",
        "msn.com": "Outlook",
        "yahoo.com": "Yahoo",
        "yahoo.com.cn": "Yahoo",
        "icloud.com": "iCloud",
        "me.com": "iCloud",
        "qq.com": "QQ邮箱",
        "vip.qq.com": "QQ邮箱",
        "foxmail.com": "QQ邮箱",
        "163.com": "163邮箱",
        "126.com": "126邮箱",
        "yeah.net": "网易",
        "sina.com": "新浪邮箱",
        "139.com": "中国移动",
        "189.cn": "中国电信",
        "aliyun.com": "阿里云邮箱",
    }
    return provider_map.get(domain, domain or "未知")
