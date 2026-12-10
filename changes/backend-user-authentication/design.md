# Authentication Backend Design

## Context

SmartOffice AI 当前只有 Vue 前端，`front-end/src/stores/user.ts` 通过定时器生成模拟用户和 `mock-token`。路由守卫依赖该 store 的 `isAuthenticated` 状态，因此后端接入必须保持 store 对外的核心状态接口，同时替换登录、注册和会话恢复的内部实现。

本变更新增 `backend/` Python 服务，目标运行时为 Python 3.11+、FastAPI 0.115+、SQLAlchemy 2、asyncmy、PyJWT、Passlib、Redis 7 和 MySQL 8。生产数据库目标是本机 Navicat “本地BD”连接下的 `ai_office_assistant`。当前 MySQL80 服务显示运行，但未确认 TCP `3306` 可访问；Redis 服务也未运行，因此实现必须提供清晰的启动检查和隔离测试配置。

主要利益相关方是使用登录页面的终端用户、维护认证服务的后端开发者，以及依赖受保护路由的前端开发者。认证模块只覆盖账号密码认证，不承担消息、文档、模型或第三方身份提供商业务。

## Goals

- 提供与 PRD 基础路径和响应 envelope 一致的注册、登录、刷新 API。
- 让密码、JWT 签名密钥、数据库凭据和 Redis 凭据不进入日志、响应或版本库。
- 使用异步 MySQL 连接池和 SQLAlchemy 参数绑定，保证并发请求下的事务边界和唯一约束。
- 通过 Redis 管理限流计数与 refresh token 轮换状态，并在生产配置下对 Redis 故障 fail closed。
- 将现有 Vue 认证页面接入真实 API，保持路由重定向和用户状态恢复行为。
- 让单元测试不依赖外部服务，让集成测试只连接显式配置的测试数据库。
- 通过 OpenAPI 自动文档和认证接口说明使前端调用契约可验证。

## Decisions

### Decision: Use a layered FastAPI service

**Choice**：按配置、数据库、模型、schema、仓储、服务、路由和中间件分层；路由只负责 HTTP 转换，认证业务集中在 service 层。

**Rationale**：分层可以把 Pydantic 输入校验、SQLAlchemy 事务、密码哈希、JWT 和 Redis 状态隔离，使单元测试不必启动完整服务，也避免在路由中重复安全逻辑。

**Alternatives considered**：将 SQL 查询和 Token 生成直接写在路由函数中实现速度更快，但难以测试、容易产生不一致的错误处理，并扩大后续业务模块的耦合，因此不采用。

### Decision: Use SQLAlchemy async ORM with asyncmy and Alembic

**Choice**：使用 `mysql+asyncmy` URL、SQLAlchemy `AsyncEngine`/`AsyncSession` 和可配置连接池；使用 Alembic 管理 `users` 表迁移，唯一约束由数据库最终保证。

**Rationale**：这是 PRD 指定的异步技术路线，能够复用 ORM 查询参数绑定并正确处理并发注册的唯一冲突。迁移脚本使开发、测试和部署环境的 schema 变化可追踪。

**Alternatives considered**：直接执行一次性 SQL 初始化脚本依赖人工顺序且无法表达后续变更；同步 PyMySQL 会阻塞异步请求。因此二者只保留为诊断或运维辅助，不作为应用数据访问路径。

### Decision: Use bcrypt through Passlib for password hashing

**Choice**：使用 Passlib `CryptContext` 的 bcrypt scheme，默认 work factor 12，并允许通过配置调整测试环境的成本。

**Rationale**：bcrypt 在 PRD 的允许范围内，生态成熟，适合当前模块的密码长度和部署目标；抽象为统一 password service 后可以在不改 API 的情况下迁移到 Argon2。

**Alternatives considered**：Argon2id 的抗 GPU 能力更强，但会增加当前环境的原生依赖和调参验证工作；SHA 家族或可逆加密不满足密码存储要求，因此不采用。

### Decision: Use short-lived access JWTs and rotating Redis-backed refresh JWTs

**Choice**：Access Token 有效期固定为 3600 秒；Refresh Token 默认 24 小时，`remember=true` 时 30 天。Refresh JWT 带 `type=refresh`、`sub`、`jti`、`iat`、`exp`，Redis 保存可用状态和轮换结果；成功刷新后原 `jti` 原子失效并签发新 token。

**Rationale**：短 Access Token 限制泄露窗口，JWT 保持 API 的 Bearer 规范，Redis 让轮换和撤销状态可控且不需要把 refresh token 明文持久化到 MySQL。

**Alternatives considered**：只使用长效 Access Token 实现简单但无法安全撤销；只在 MySQL 保存 session 会增加认证请求延迟和数据库压力；无状态 refresh token 无法阻止重放，因此不采用。

### Decision: Preserve PRD login field while accepting phone identifiers

**Choice**：登录请求继续使用 PRD 的 `email` 字段名；服务把它解释为 email 或 phone identifier，并按规范化后的值查询。

**Rationale**：既保持 PRD/OpenAPI 兼容，又满足已确认的方案 A 和现有前端“邮箱或手机号”界面，避免在首批变更中引入两个重复登录接口。

**Alternatives considered**：改为 `identifier` 更语义准确，但会破坏既有接口文档；增加 `/login-by-phone` 会复制凭据验证和限流逻辑，因此不采用。

### Decision: Store browser sessions according to remember policy

**Choice**：Access Token 保存在 Pinia 内存；`remember=false` 时把会话放在 `sessionStorage`，`remember=true` 时放在 `localStorage`。前端只发送 Authorization Bearer header，不把密码持久化。

**Rationale**：该策略与现有前端 store 的恢复模型接近，并明确区分临时会话和持久登录。后端仍通过短 Access Token、Refresh Token 轮换和 API 限流降低风险。

**Alternatives considered**：HttpOnly cookie 能降低 XSS 读取 refresh token 的风险，但需要调整当前 Bearer refresh 契约、CORS 和跨端口 cookie 行为；在本次限定的前端接入范围内暂不采用，风险会记录到后续安全加固项。

### Decision: Fail closed for Redis-protected authentication operations

**Choice**：注册、登录和刷新在必须执行限流或 refresh 状态检查时无法访问 Redis，则返回 `503`，生产配置不允许自动切换到无状态或仅内存限流。

**Rationale**：认证接口关闭限流或撤销检查会把依赖故障转化为安全漏洞。开发单元测试使用 fakeredis，API 测试使用可注入的 Redis fake，不把本地 Redis 缺失伪装成生产可用。

**Alternatives considered**：内存 fallback 可以让单进程本地开发更方便，但多实例下限流失效且会掩盖部署错误；仅记录告警继续放行风险更高，因此不采用。

### Decision: Use a standard response envelope and centralized exception mapping

**Choice**：所有认证成功和已知错误返回 `code`、`message`、`data`、`timestamp`；全局异常处理器负责 Pydantic、数据库唯一冲突、JWT、限流和依赖异常到 HTTP 状态的映射。

**Rationale**：前端只需处理一个稳定结构，后端避免把 SQL、traceback 和内部依赖细节泄漏给用户。机器可读错误码仍能支持表单字段级提示。

**Alternatives considered**：让每个路由自行构造错误响应会导致状态码和消息漂移；直接返回 FastAPI 默认 validation detail 无法满足 PRD envelope，因此不采用。

## Risks And Trade-Offs

- **MySQL 服务不可达**：当前端口未验证可用，真实集成测试无法在实现前运行。应用将提供启动诊断；测试默认使用显式 test database 配置，生产数据库连接验证作为执行阶段的环境门禁。
- **Redis 服务不可用**：本地开发需要启动 Redis 才能执行完整 API 集成测试；fakeredis 只覆盖单元和隔离测试，不能证明真实网络、认证和持久化配置正确。
- **浏览器存储的 XSS 暴露面**：为兼容现有前端和 PRD Bearer 契约，refresh token 会随会话策略进入 Web Storage。Vue 默认转义模板文本并配合输入校验降低风险，但 HttpOnly cookie 应作为后续安全变更。
- **登录字段命名不理想**：`email` 同时接受手机号会增加文档解释成本，但保留 PRD 契约可避免前后端分叉。
- **密码哈希成本与延迟**：bcrypt work factor 12 会消耗 CPU。测试环境通过配置降低成本，生产压测需要确认 P50/P99 目标与并发容量之间的平衡。
- **错误信息与账号枚举**：登录使用统一凭据错误，注册对重复字段返回明确冲突信息以支持用户修正；这在可用性和枚举防护之间做了限定折衷。
- **数据库角色权限**：本地使用的 root 账号便于开发但不适合部署。环境模板会支持专用最小权限账号，生产切换不在本变更范围内。
