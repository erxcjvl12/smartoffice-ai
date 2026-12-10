"""DeepSeek 自检。默认仅检查本地配置；--live 才使用 Key 发送一次最小对话。"""
import argparse
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.config import settings
from app.services.deepseek_service import resolve_model, stream_events


async def check_live(mode: str) -> int:
    answer = ""
    async for event in stream_events(
        [{"role": "user", "content": "请只回复 OK"}], mode=mode,
    ):
        if "e" in event:
            print(event["e"])
            return 1
        answer += event.get("c", "")
    if not answer.strip():
        print("DeepSeek 返回了空答案，请检查模型配置后重试。")
        return 1
    print("DeepSeek 真实流式调用成功，已收到非空回答。")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="使用当前 Key 调用供应商，会产生少量用量")
    parser.add_argument("--mode", choices=["quick", "deep"], default="quick")
    args = parser.parse_args()
    model, mode = resolve_model(None, args.mode)
    print(f"配置文件：{Path(__file__).resolve().parent.parent / '.env'}")
    print(f"模型：{model}；模式：{mode}；超时：{settings.DEEPSEEK_TIMEOUT:g} 秒")
    configured = bool(settings.DEEPSEEK_API_KEY.strip())
    print(f"API Key：{'已配置（未验证）' if configured else '未配置，等待填入'}")
    if not args.live:
        print("本地配置检查完成；未请求 DeepSeek，未验证密钥、余额或网络。")
        return 0
    if not configured:
        print("请先填写后端 .env 中的 DEEPSEEK_API_KEY。")
        return 1
    return asyncio.run(check_live(mode))


if __name__ == "__main__":
    raise SystemExit(main())
