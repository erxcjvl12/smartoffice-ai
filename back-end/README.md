# SmartOffice AI 后端 — 用户认证模块

> 严格按照 `2-产品需求文档（PRD）.md` 第 5.2.1 / 7.1 / 9 节技术规格实现

## 技术栈

DeepSeek 对话接入、配置与验收步骤见 [DEEPSEEK_SETUP.md](DEEPSEEK_SETUP.md)。

| 组件 | 版本 | 用途 |
|------|------|------|
| Python | 3.11+ | 编程语言 |
| FastAPI | 0.115+ | Web 框架 |
| SQLAlchemy | 2.0+ | 异步 ORM |
| asyncmy | 0.2+ | MySQL 异步驱动 |
| Pydantic | 2.5+ | 数据校验 |
| PyJWT | 2.8+ | JWT 签发/校验 |
| bcrypt | 4.0+ | 密码哈希 |
| slowapi | 0.1.9 | 接口限流 |

## 目录结构

```
back-end/
├── app/
│   ├── api/             # 路由层
│   │   ├── deps.py      # 依赖注入
│   │   └── v1/
│   │       ├── auth.py  # 认证接口
│   │       └── users.py # 用户接口
│   ├── core/            # 核心模块
│   │   ├── config.py    # 配置
│   │   ├── security.py  # JWT/密码
│   │   └── exceptions.py# 异常体系
│   ├── db/              # 数据库
│   │   ├── base.py      # ORM 基类
│   │   └── session.py   # 异步会话
│   ├── models/          # ORM 模型
│   │   └── user.py
│   ├── schemas/         # Pydantic 模型
│   │   ├── auth.py
│   │   ├── user.py
│   │   └── common.py
│   ├── services/        # 业务逻辑
│   │   └── user_service.py
│   ├── utils/           # 工具
│   │   └── rate_limit.py
│   └── main.py          # FastAPI 入口
├── scripts/
│   └── init_db.py       # 数据库初始化
├── tests/               # 测试
│   ├── conftest.py
│   └── test_auth.py
├── .env / .env.example  # 环境变量
├── requirements.txt
└── pyproject.toml
```

## 快速开始

### 1. 安装依赖

```bash
cd back-end
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

### 2. 配置环境

复制 `.env.example` → `.env`，根据 Navicat 本地连接"本地BD"修改：

```ini
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=你的Navicat密码
MYSQL_DATABASE=ai_office_assistant
```

### 3. 初始化数据库

```bash
python scripts/init_db.py
```

> 脚本会：① 创建数据库（若不存在）② 创建所有表

### 4. 启动服务

```bash
python -m app.main
# 或
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

访问：
- API 文档：http://localhost:8000/docs
- 健康检查：http://localhost:8000/health

### 5. 运行测试

```bash
pytest                              # 全部测试
pytest tests/test_auth.py -v        # 单个文件
pytest --cov=app --cov-report=html  # 覆盖率
```

### QQ 邮箱验证码

在 `back-end/.env` 中设置以下字段。授权码只写入本地 `.env`，不要放进前端或提交到仓库。

```ini
MAIL_BACKEND=smtp
MAIL_FROM=SmartOffice AI <your-account@qq.com>
MAIL_SMTP_HOST=smtp.qq.com
MAIL_SMTP_PORT=465
MAIL_SMTP_USE_SSL=true
MAIL_SMTP_USE_TLS=false
MAIL_SMTP_USER=your-account@qq.com
MAIL_SMTP_PASSWORD=完整邮箱SMTP授权码
```

修改 `.env` 后需重新启动后端。Windows 下建议使用 UTF-8 模式启动，避免配置文件读取编码错误：

```powershell
.venv\Scripts\python.exe -X utf8 -m app.main
```

在 `back-end` 目录检查连接和登录：

```powershell
.venv\Scripts\python.exe -X utf8 scripts/check_smtp.py --connection-only
.venv\Scripts\python.exe -X utf8 scripts/check_smtp.py
```

向自己的邮箱发送一封测试邮件：

```powershell
.venv\Scripts\python.exe -X utf8 scripts/check_smtp.py --send-to your-account@qq.com
```

测试脚本发送的验证码不写入数据库，不能用于实际登录或重置密码。业务验证码通过
`POST /api/v1/auth/verification-code` 发送，输入包含 `email` 和 `purpose`；
`purpose` 支持 `register`、`login`、`reset_password`、`change_email`。
`POST /api/v1/auth/forgot-password` 仅为已有该邮箱的账户发送重置码。
SMTP 发送失败时，这两个接口返回错误，不提示已发送成功。

当前注册页仍使用用户名和密码，账户邮箱自动生成占位地址；仅配置 SMTP 不会自动启用注册邮箱验证，
也不会把发件邮箱绑定到已有账户。若需注册时校验邮箱，需要同时接入注册表单与后端注册逻辑。

## API 接口

### 1. 用户注册

```
POST /api/v1/auth/register
Content-Type: application/json

{
  "username": "test_user",
  "email": "test@example.com",
  "password": "Test1234Pass",
  "phone": "13800138000"  // 可选
}
```

### 2. 用户登录

```
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "test@example.com",
  "password": "Test1234Pass",
  "remember_me": true  // 可选
}
```

### 3. 刷新 Token

```
POST /api/v1/auth/refresh
Content-Type: application/json

{
  "refresh_token": "eyJhbGc..."
}
```

### 4. 获取当前用户

```
GET /api/v1/users/me
Authorization: Bearer <access_token>
```

### 5. 修改资料

```
PATCH /api/v1/users/me
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "username": "new_name",  // 可选
  "avatar": "https://...",
  "phone": "13800138000"
}
```

### 6. 修改密码

```
POST /api/v1/users/me/password
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "old_password": "Test1234Pass",
  "new_password": "NewPass1234"
}
```

## 统一响应格式

成功：
```json
{
  "code": 200,
  "message": "success",
  "data": { ... },
  "timestamp": 1720886400
}
```

失败：
```json
{
  "code": 401,
  "message": "邮箱或密码错误",
  "data": null,
  "timestamp": 1720886400
}
```

## 错误码

| 错误码 | HTTP | 含义 |
|--------|------|------|
| 200 | 200 | 成功 |
| 400 | 400 | 请求参数错误 |
| 422 | 422 | 参数校验失败 |
| 401 | 401 | 未认证 / Token 无效 / Token 过期 |
| 403 | 403 | 账户被禁用 |
| 404 | 404 | 资源不存在 |
| 409 | 409 | 资源冲突（邮箱/用户名已存在） |
| 429 | 429 | 请求过于频繁 |
| 500 | 500 | 服务器内部错误 |

## 安全措施

| 措施 | 实现 |
|------|------|
| 密码加密 | bcrypt (cost=12) |
| Token | JWT (HS256) + 过期控制 |
| Refresh Token | 7 天长效，前端持久化 |
| SQL 注入 | SQLAlchemy 参数化查询（所有 ORM） |
| XSS | Pydantic 严格模式 + 输出转义 |
| CORS | 白名单 + 凭证模式 |
| 限流 | slowapi（IP 维度，注册 5/h、登录 10/min） |
| 时序攻击 | bcrypt.checkpw 恒定时间 |
| 邮箱枚举 | 登录失败统一返回"邮箱或密码错误" |
| 密码强度 | 8-32 位 + 大小写 + 数字 |
| 账户状态 | 0=禁用，1=正常；JWT 内仅放 role |

## 数据库连接池

```python
pool_size=10           # 常驻连接
max_overflow=20        # 峰值额外连接
pool_recycle=3600      # 1 小时回收，防 MySQL 8h 断开
pool_pre_ping=True     # 自动剔除死连接
```

## 限流策略

| 接口 | 限额 | 维度 |
|------|------|------|
| POST /auth/register | 5 次/小时 | IP |
| POST /auth/login | 10 次/分钟 | IP |
| POST /auth/refresh | 30 次/分钟 | IP |

## 已实现功能

- [x] MySQL 异步连接池
- [x] 用户注册（邮箱/手机/密码强度校验）
- [x] 用户登录（JWT 双 Token）
- [x] Token 刷新
- [x] 当前用户查询
- [x] 资料修改
- [x] 密码修改
- [x] 统一异常处理
- [x] 接口限流
- [x] CORS
- [x] Swagger 文档
- [x] 健康检查
- [x] 单元/集成测试

## 待扩展（后续模块）

- [ ] 邮箱验证（注册激活 / 找回密码）
- [ ] 短信验证码
- [ ] OAuth 第三方登录（微信/钉钉）
- [ ] RBAC 权限细化
- [ ] 操作审计日志
- [ ] Redis 黑名单（Token 主动失效）
