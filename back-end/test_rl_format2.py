"""测试限流错误响应格式"""
import requests

url = "http://127.0.0.1:8000/api/v1/auth/register"
for i in range(55):
    r = requests.post(url, json={
        "username": f"finalrltest{i:03d}",
        "email": f"finalrltest{i:03d}@gmail.com",
        "password": "Test123456"
    })
    if r.status_code == 429:
        print(f"第 {i+1} 次触发限流")
        print(f"状态码: {r.status_code}")
        ct = r.headers.get("content-type", "n/a")
        print(f"Content-Type: {ct}")
        print(f"响应: {r.text}")
        try:
            body = r.json()
            if "code" in body and "message" in body and "data" in body:
                print("OK 响应是标准 APIResponse 信封格式")
                print(f"  code: {body['code']}")
                print(f"  message: {body['message']}")
            else:
                print("FAIL 响应不是标准格式")
        except Exception as e:
            print(f"FAIL JSON 解析失败: {e}")
        break
else:
    print(f"55 次都未触发限流（最后状态: {r.status_code}）")
