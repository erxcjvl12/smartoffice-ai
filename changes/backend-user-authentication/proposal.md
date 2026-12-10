# 用户认证后端闭环

## Why

现有 SmartOffice AI 前端的登录和注册流程仍由 Pinia 生成模拟用户与模拟 Token，无法验证真实账号、持久化用户数据或保护受限页面。项目需要一个与 PRD 一致的认证后端，连接本机 MySQL `ai_office_assistant` 数据库，并为前端提供可测试、可续期、可限流的 RESTful 接口。

## What Changes

- 创建 FastAPI 后端基础结构，提供配置管理、统一响应、异常处理、数据库会话和 API 文档。
- 使用 SQLAlchemy 2 异步 ORM 与 asyncmy 连接 MySQL，建立连接池和 `users` 表迁移。
- 实现用户注册、邮箱或手机号登录、Access Token 刷新和当前用户认证依赖。
- 使用 bcrypt 或 Argon2 哈希密码，禁止明文密码进入数据库、日志和 API 响应。
- 使用 JWT Access Token 与 Refresh Token 管理会话，支持前端“记住我”对应的刷新会话生命周期。
- 使用 Redis 实现认证接口按 IP/账号维度的请求频率限制。
- 将现有 Vue 登录和注册页面从模拟 store 调用切换为真实 API，并保持现有路由守卫和用户状态接口兼容。
- 提供单元测试、MySQL 集成测试、认证接口测试、边界输入测试和认证 API 调用文档。

## Scope

### In

- FastAPI、Pydantic、SQLAlchemy、asyncmy、JWT、密码哈希和 Redis 限流的认证基础设施。
- PRD `users` 表中的认证相关字段：用户名、邮箱、密码哈希、手机号、状态、角色、配额字段、最后登录时间和时间戳。
- `POST /api/v1/auth/register`、`POST /api/v1/auth/login`、`POST /api/v1/auth/refresh`。
- 用户名、邮箱、手机号和密码的格式校验，重复用户名/邮箱/手机号处理，禁用账号处理和错误凭据处理。
- Bearer Token 认证、Refresh Token 轮换/失效策略、记住登录状态和统一错误码。
- SQLAlchemy 参数化查询、输入规范化、敏感字段脱敏、CORS 配置和认证接口限流。
- 现有前端认证 store、登录页、注册页和路由守卫的 API 接入。
- 环境变量模板、数据库迁移/初始化脚本、Swagger/OpenAPI 文档和自动化测试。

### Out

- 短信或邮件验证码、邮箱验证、手机验证、找回密码和密码重置。
- 微信、企业微信、钉钉等第三方登录。
- 单点登录、企业 IP 白名单、强制下线管理后台和完整审计中心。
- 对话、文档、图片、搜索、模型管理及其他非认证业务。
- 生产部署、TLS 证书、CI/CD、跨地域灾备和完整监控平台。

## Impact

- **Backend**：新增后端服务、配置、ORM 模型、迁移、认证服务、API 路由、中间件和测试。
- **Database**：在 `ai_office_assistant` 中创建或迁移 `users` 表；数据库账号和密码仅通过本地环境变量注入。
- **Frontend**：修改认证 store 和登录/注册提交逻辑，使真实认证结果驱动路由与会话恢复。
- **Operations**：本地运行需要可访问的 MySQL `127.0.0.1:3306` 和 Redis 服务；当前 MySQL80 服务虽显示运行，但端口尚未验证可用。
- **Security**：密码只保存为单向哈希；Token、数据库密码和其他敏感值不写入日志或仓库。

## Capabilities

- **Authentication API**：注册、登录、刷新 Token 和统一错误响应。
- **User Persistence**：MySQL 用户模型、唯一约束、状态校验和异步连接池。
- **Session Security**：JWT Bearer 认证、Refresh Token 生命周期、记住登录和 Token 轮换。
- **Abuse Protection**：按 IP/账号限流、认证失败处理和输入安全校验。
- **Frontend Integration**：真实 API 调用、Token 保存/恢复、退出登录和路由保护。
- **Verification**：单元、接口、集成和边界条件测试，以及 OpenAPI 使用说明。
