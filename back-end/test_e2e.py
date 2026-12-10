"""端到端测试：注册完整流程"""
import urllib.request
import json

BASE = "http://127.0.0.1:8000/api/v1/auth"


def post(path, data):
    req = urllib.request.Request(
        f"{BASE}{path}",
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode())


def get(path, params=None):
    from urllib.parse import urlencode
    if params:
        path += "?" + urlencode(params)
    req = urllib.request.Request(f"{BASE}{path}")
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode())


# ===================== 1. 检查用户名 =====================
print("=" * 60)
print("1. 检查用户名 'newuser2026'")
status, body = get("/check-availability", {"field": "username", "value": "newuser2026"})
print(f"   HTTP {status}: {body}")

# ===================== 2. 检查邮箱 =====================
print("\n2. 检查邮箱 'test_2026@163.com'")
status, body = get("/check-availability", {"field": "email", "value": "test_2026@163.com"})
print(f"   HTTP {status}: {body}")

# ===================== 3. 发送注册验证码 =====================
print("\n3. 发送注册验证码 'test_2026@163.com'")
status, body = post("/verification-code", {
    "email": "test_2026@163.com",
    "purpose": "register"
})
print(f"   HTTP {status}: {body}")

# ===================== 4. 发送重置密码验证码 =====================
print("\n4. 发送重置密码验证码（不存在的邮箱，验证防枚举）")
status, body = post("/forgot-password", {
    "email": "nonexistent_email_2026@qq.com"
})
print(f"   HTTP {status}: {body}")

# ===================== 5. 重复发送（验证 60s 冷却） =====================
print("\n5. 再次发送验证码（应触发 60s 冷却）")
status, body = post("/verification-code", {
    "email": "test_2026@163.com",
    "purpose": "register"
})
print(f"   HTTP {status}: {body}")

# ===================== 6. 测试 register 接口接受 verification_code =====================
print("\n6. 测试 register 接口（缺验证码时）")
status, body = post("/register", {
    "username": "testuser_2026",
    "email": "test_2026@163.com",
    "password": "Test1234",
    "phone": None,
    "verification_code": None
})
print(f"   HTTP {status}: {body}")

print("\n" + "=" * 60)
print("✅ 全部接口验证完成")
