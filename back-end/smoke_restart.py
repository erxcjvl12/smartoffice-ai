"""Quick smoke test: backend + frontend + vite proxy"""
import asyncio

import httpx


async def main():
    async with httpx.AsyncClient(timeout=10) as cli:
        r = await cli.get("http://127.0.0.1:8000/health")
        print(f"[backend ] /health          -> {r.status_code} {r.json()}")

        r = await cli.get("http://127.0.0.1:5173/")
        print(f"[frontend] /                -> {r.status_code}  bytes={len(r.text)}")

        r = await cli.get("http://127.0.0.1:5173/api/v1/users/me")
        b = r.json()
        print(f"[proxy   ] /api/v1/users/me -> {r.status_code}  {b.get('message')}")


asyncio.run(main())
