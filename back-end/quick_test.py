"""Quick check: backend chat works with model='deepseek-v3' (frontend's id)"""
import asyncio
import json

import httpx


async def main():
    async with httpx.AsyncClient() as cli:
        # 1) Login
        r = await cli.post(
            "http://127.0.0.1:8000/api/v1/auth/login",
            json={"username": "doctest33233", "password": "Test1234abcd"},
        )
        if r.status_code != 200:
            print(f"login FAIL: {r.status_code} {r.text[:200]}")
            return
        token = r.json()["data"]["access_token"]
        print(f"login OK, token[:20]={token[:20]}")

        # 2) Chat WITHOUT model (use default deepseek-chat)
        r2 = await cli.post(
            "http://127.0.0.1:8000/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "messages": [{"role": "user", "content": "你好"}],
                "attachments": [],
            },
        )
        print(f"chat status={r2.status_code}")
        if r2.status_code != 200:
            print(f"body[:300]={r2.text[:300]}")
            return
        chunks = []
        for line in r2.text.split("\n"):
            if line.startswith("data: "):
                d = line[6:].strip()
                if d == "[DONE]":
                    break
                try:
                    p = json.loads(d)
                    if "c" in p:
                        chunks.append(p["c"])
                except Exception:
                    pass
        full = "".join(chunks)
        print(f"reply: {full[:150]}")


asyncio.run(main())
