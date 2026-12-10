"""E2E test: multi-format uploads + format whitelist rejection"""
import asyncio
import time

import httpx

BASE = "http://127.0.0.1:8000"


async def main():
    async with httpx.AsyncClient() as cli:
        ts = int(time.time())
        uname = f"fmtdiag{ts % 100000}"
        # 1) Register
        r = await cli.post(
            f"{BASE}/api/v1/auth/register",
            json={"username": uname, "password": "Test1234abcd"},
        )
        token = r.json()["data"]["access_token"]
        print(f"[1] register: user_id={r.json()['data']['user_id']}")

        # 2) Upload various formats
        cases = [
            ("test.py", 'print("Hello AI")\n' * 30, "text/x-python"),
            ("test.json", '{"key": "value", "items": [1,2,3,4,5]}' * 20, "application/json"),
            ("test.md", "# Test Markdown\n\nAIDOC-2026 secret info." * 30, "text/markdown"),
            ("test.csv", "name,age\nAlice,30\nBob,25\nCharlie,35\n" * 20, "text/csv"),
            ("test.html", "<html><body><h1>Hello</h1><p>Test content</p></body></html>" * 20, "text/html"),
        ]
        for name, content, ctype in cases:
            r = await cli.post(
                f"{BASE}/api/v1/documents/upload",
                headers={"Authorization": f"Bearer {token}"},
                files={"file": (name, content.encode(), ctype)},
            )
            d = r.json().get("data", {})
            print(
                f"[upload] {name}: status={r.status_code} "
                f"doc_status={d.get('status')} "
                f"chars={d.get('extracted_chars')}"
            )

        # 3) Reject unsupported format
        r = await cli.post(
            f"{BASE}/api/v1/documents/upload",
            headers={"Authorization": f"Bearer {token}"},
            files={"file": ("test.exe", b"binary data", "application/octet-stream")},
        )
        print(f"[upload.exe]: status={r.status_code} msg={r.json().get('message')[:80]}")

        # 4) Reject too large file (>100MB)
        big_content = b"x" * (101 * 1024 * 1024)
        r = await cli.post(
            f"{BASE}/api/v1/documents/upload",
            headers={"Authorization": f"Bearer {token}"},
            files={"file": ("big.txt", big_content, "text/plain")},
        )
        print(f"[upload.big]: status={r.status_code} msg={r.json().get('message')[:80]}")


asyncio.run(main())
