# Execution Contract: 用户注册功能完整开发

## Intent Lock

实现 SmartOffice AI 的前后端注册闭环：Vue 注册页面通过 HTTP 调用 FastAPI 后端 /api/v1/auth/register，后端完成输入校验、唯一性检查、bcrypt 密码哈希、MySQL 持久化，返回 JWT access/refresh token 会话，前端存储会话并跳转到应用主页。

数据库：MySQL i_office_assistant @ 127.0.0.1:3306（密码 <MYSQL_PASSWORD_FROM_LOCAL_ENV>）

## Scope Fence

**本次必须完成：**
- 注册 API 密码长度上限校验（8-32）
- 注册时手机号唯一性检查
- 409 冲突响应含字段级标识
- 验证 MySQL 连接可用 + users 表存在
- 启动后端，验证 前端注册页 -> 后端API -> MySQL 完整链路

**本次不做：**
- 邮箱/短信验证码、找回密码、第三方登录
- Redis 限流（已有实现不修改）
- 登录/刷新/用户资料等其他端点

## Approved Behavior

### B1: 注册请求校验增强

| 行为 | 当前状态 | 目标 |
|---|---|---|
| password 8-32位 | 仅校验>=8 | 增加<=32上限 |
| phone 唯一性 | 未检查 | 增加 phone 查重 |
| 409 含字段标识 | 无字段标识 | 增加 duplicate_field |

### B2: MySQL 连接与数据库就绪

- 确认 MYSQL_PASSWORD=<MYSQL_PASSWORD_FROM_LOCAL_ENV> 已配置
- 验证 ai_office_assistant 可连接
- 确认 users 表存在（如缺失则创建）

### B3: 端到端注册流程验证

- 前端 localhost:5173/register 表单与后端 RegisterRequest schema 对齐
- 验证字段：username, email, password, phone
- 成功->返回token->跳转; 重复->字段级错误

## Constraints

- bcrypt cost=12 密码哈希，不可逆
- 密码不入日志/响应
- email 统一 lower() 后比较
- 响应格式: {code, message, data, timestamp}

## Execution Batches

### Batch R1: 注册接口缺陷修复 (~30min)

| 操作 | 路径 | 变更 |
|---|---|---|
| Modify | back-end/app/core/security.py | validate_password_strength 增加<=32上限 |
| Modify | back-end/app/services/user_service.py | register() 增加 phone 唯一性检查+字段标识 |
| Modify | back-end/app/core/exceptions.py | UserExistsException 携带 duplicate_field |

### Batch R2: 数据库连接验证 (~10min)

- 确认 MySQL 连接可用
- 确认 users 表存在

### Batch R3: 端到端验证 (~15min)

- 启动前后端，测试注册流程

## Test Obligations

- password 8-32 边界校验
- phone 唯一性拒绝
- 409 响应含 duplicate_field
- 端到端注册成功/重复

## Review Gate

- B1: 测试套件全部通过
- B2: MySQL users 表可查询
- B3: 前端到后端完整链路可用

## Escalation Rules

| 条件 | 操作 |
|---|---|
| MySQL 不可用 | 路由 bug-investigator |
| 测试套件存在失败 | 路由 bug-investigator |
| 前端未启动 | 启动 dev server |
