"""Simulate the user flow: login → upload doc → chat with doc → verify real response"""
import asyncio
import json

import httpx

BASE = "http://127.0.0.1:8000"


async def main():
    async with httpx.AsyncClient() as cli:
        # 1) Login
        r = await cli.post(
            f"{BASE}/api/v1/auth/login",
            json={"username": "doctest33233", "password": "Test1234abcd"},
        )
        token = r.json()["data"]["access_token"]
        print(f"[1] login OK")

        # 2) Upload doc
        with open(r"D:\AI项目开发\test-document.txt", "rb") as f:
            content = f.read()
        r = await cli.post(
            f"{BASE}/api/v1/documents/upload",
            headers={"Authorization": f"Bearer {token}"},
            files={"file": ("test-document.txt", content, "text/plain")},
        )
        doc = r.json()["data"]
        print(f"[2] upload: status={doc['status']} kimi_id={doc['kimi_file_id'][:15]}... chars={doc['extracted_chars']}")

        # 3) Chat WITH doc (mimic frontend payload - no model)
        r = await cli.post(
            f"{BASE}/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "messages": [
                    {"role": "user", "content": "请用一句话总结这份文档的第三阶段任务"}
                ],
                "attachments": [doc["kimi_file_id"]],
            },
        )
        print(f"[3] chat status={r.status_code}")
        chunks = []
        for line in r.text.split("\n"):
            if line.startswith("data: "):
                d = line[6:].strip()
                if d == "[DONE]":
                    break
                try:
                    p = json.loads(d)
                    if "c" in p:
                        chunks.append(p["c"])
                    if "e" in p:
                        print(f"   ! error: {p['e']}")
                except Exception:
                    pass
        full = "".join(chunks)
        print(f"[3] reply: {full}")

        # 4) Verify the response is real (not empty, references doc)
        if "智能问答" in full or "第三阶段" in full:
            print(f"[OK] chat works with attachment - reply references doc!")
        elif full:
            print(f"[OK] chat works (got {len(full)} chars) but may not reference doc")
        else:
            print(f"[FAIL] empty reply")

        # 5) Chat WITHOUT doc
        r = await cli.post(
            f"{BASE}/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "messages": [{"role": "user", "content": "你好"}],
                "attachments": [],
            },
        )
        chunks2 = []
        for line in r.text.split("\n"):
            if line.startswith("data: "):
                d = line[6:].strip()
                if d == "[DONE]":
                    break
                try:
                    p = json.loads(d)
                    if "c" in p:
                        chunks2.append(p["c"])
                except Exception:
                    pass
        full2 = "".join(chunks2)
        print(f"[5] chat without doc: {full2[:80]}")

        # 6) Cleanup
        r = await cli.delete(
            f"{BASE}/api/v1/documents/{doc['id']}",
            headers={"Authorization": f"Bearer {token}"},
        )
        print(f"[6] delete: status={r.status_code}")


asyncio.run(main())
