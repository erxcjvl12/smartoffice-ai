"""限流工具（基于 slowapi）"""
from slowapi import Limiter
from slowapi.util import get_remote_address


# 全局限流器：基于客户端 IP
limiter = Limiter(key_func=get_remote_address)
