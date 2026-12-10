"""测试限流错误响应格式"""
import requests
import json

url = "http://127.0.0.1:8000/api/v1/auth/register"
# 临时改用 127.0.0.1 直连测试 51 次以触发限流
for i in range(51):
    r = requests.post(url, json={
        "username": f"rltest{i:03d}",
        "email": f"rltest{i:03d}@gmail.com",
        "password": "Test123456"
    })
    if r.status_code == 429:
        print(f"第 {i+1} 次触发限流！")
        print(f"状态码: {r.status_code}")
        print(f"响应: {r.text}")
        print()
        print(f"Content-Type: {r.headers.get('content-type')}")
        # 验证是否为标准 envelope
        body = r.json()
        if "code" in body and "message" in body and "data" in body:
            print("✓ 响应是标准 APIResponse 信封格式")
        else:
            print("✗ 响应不是标准格式")
        break
else:
    print("未触发限流（可能限流已被放宽）")
