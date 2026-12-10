"""E2E test: register → login → upload doc → chat with doc"""
import json
import sys
import time
import urllib.request
import urllib.error
import urllib.parse
import mimetypes
import uuid
import os

BASE = "http://127.0.0.1:8000"


def req(method, path, body=None, headers=None, files=None):
    url = BASE + path
    headers = headers or {}
    if files:
        # multipart/form-data
        boundary = uuid.uuid4().hex
        headers["Content-Type"] = f"multipart/form-data; boundary={boundary}"
        body_bytes = b""
        for k, v in files.items():
            body_bytes += f"--{boundary}\r\n".encode()
            if isinstance(v, tuple):
                field_name, filename, content = v
                body_bytes += f'Content-Disposition: form-data; name="{field_name}"; filename="{filename}"\r\n'.encode()
                body_bytes += b"Content-Type: application/octet-stream\r\n\r\n"
                body_bytes += content
            else:
                body_bytes += f'Content-Disposition: form-data; name="{k}"\r\n\r\n'.encode()
                body_bytes += v.encode()
            body_bytes += b"\r\n"
        body_bytes += f"--{boundary}--\r\n".encode()
        data = body_bytes
    elif body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    else:
        data = None

    r = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(r, timeout=60) as resp:
            return resp.status, resp.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def main():
    print("=" * 60)
    print("E2E TEST: Kimi Document Upload + Chat")
    print("=" * 60)

    # 1) Register
    print("\n[1] Register user...")
    ts = int(time.time())
    uname = f"doctest{ts % 100000}"
    status, body = req("POST", "/api/v1/auth/register",
                       body={"username": uname, "password": "Test1234abcd"})
    print(f"   status={status} body={body[:200]}")
    if status not in (200, 201):
        print("   FAIL: register")
        return 1
    j = json.loads(body)
    token = j["data"]["access_token"]
    print(f"   ✓ Got access_token (user_id={j['data']['user_id']})")

    # 2) Upload document
    print("\n[2] Upload test-document.txt to Kimi...")
    file_path = r"D:\AI项目开发\test-document.txt"
    with open(file_path, "rb") as f:
        content = f.read()
    # multipart form: 字段名=file，文件名=test-document.txt，二进制内容
    status, body = req("POST", "/api/v1/documents/upload",
                       headers={"Authorization": f"Bearer {token}"},
                       files={"file": ("file", "test-document.txt", content)})
    print(f"   status={status}")
    print(f"   body={body[:500]}")
    if status not in (200, 201):
        print("   FAIL: upload")
        return 1
    j = json.loads(body)
    doc = j["data"]
    print(f"   ✓ doc_id={doc['id']} kimi_file_id={doc['kimi_file_id']}")
    print(f"   ✓ status={doc['status']} extracted_chars={doc['extracted_chars']}")
    print(f"   ✓ filename={doc['filename']} size={doc['file_size']} type={doc['file_type']}")

    # 3) List documents
    print("\n[3] List documents...")
    status, body = req("GET", "/api/v1/documents?limit=5",
                       headers={"Authorization": f"Bearer {token}"})
    j = json.loads(body)
    print(f"   ✓ total={j['data']['total']} items={len(j['data']['items'])}")
    for item in j["data"]["items"][:3]:
        print(f"     - id={item['id']} name={item['filename']} status={item['status']} chars={item['extracted_chars']}")

    # 4) Chat WITH document attachment
    print("\n[4] Chat WITH document (asking '请总结这份文档的第三阶段任务')...")
    kimi_id = doc["kimi_file_id"]
    chat_body = {
        "messages": [
            {"role": "user", "content": "请用一句话总结这份文档的第三阶段任务。"}
        ],
        "attachments": [kimi_id],
    }
    status, body = req("POST", "/api/v1/chat/completions",
                       body=chat_body,
                       headers={"Authorization": f"Bearer {token}"})
    print(f"   status={status}")
    if status != 200:
        print(f"   FAIL: chat: {body[:300]}")
        return 1
    # Parse SSE
    chunks = []
    for line in body.split("\n"):
        if line.startswith("data: "):
            d = line[6:].strip()
            if d == "[DONE]":
                break
            try:
                p = json.loads(d)
                if "c" in p:
                    chunks.append(p["c"])
                if "e" in p:
                    print(f"   ! error from stream: {p['e']}")
            except Exception:
                pass
    reply = "".join(chunks)
    print(f"   ✓ reply ({len(reply)} chars): {reply}")

    if "基于文档" in reply or "第三阶段" in reply or "智能问答" in reply:
        print(f"   ✓ reply references doc content!")
    else:
        print(f"   ? reply might not reference doc")

    # 5) Chat WITHOUT document (control)
    print("\n[5] Chat WITHOUT document (control: '你好')...")
    chat_body2 = {
        "messages": [{"role": "user", "content": "你好，请自我介绍一下。"}],
    }
    status, body = req("POST", "/api/v1/chat/completions",
                       body=chat_body2,
                       headers={"Authorization": f"Bearer {token}"})
    chunks2 = []
    for line in body.split("\n"):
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
    reply2 = "".join(chunks2)
    print(f"   ✓ control reply ({len(reply2)} chars): {reply2[:100]}...")

    # 6) Delete document
    print("\n[6] Delete document...")
    status, body = req("DELETE", f"/api/v1/documents/{doc['id']}",
                       headers={"Authorization": f"Bearer {token}"})
    print(f"   status={status} body={body[:200]}")

    print("\n" + "=" * 60)
    print("ALL TESTS DONE")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())
