"""测试发送验证码"""
import urllib.request
import json

data = json.dumps({"email": "newuser2026@163.com", "purpose": "register"}).encode()
req = urllib.request.Request(
    "http://127.0.0.1:8000/api/v1/auth/verification-code",
    data=data,
    headers={"Content-Type": "application/json"},
)
try:
    with urllib.request.urlopen(req, timeout=5) as resp:
        body = resp.read().decode()
        print(f"HTTP {resp.status}")
        print(body)
except urllib.error.HTTPError as e:
    print(f"HTTP {e.code}")
    print(e.read().decode())
