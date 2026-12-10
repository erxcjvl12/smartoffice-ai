# DeepSeek 接入与验收

本文对应 2026-12-02 的 DeepSeek 接入与验收。新 Key 已通过两个模型的独立真实调用，并通过正在运行的前端开发代理、登录认证、后端 SSE 接口完成快速与深度模式联调。

## 调用链

`front-end/src/stores/chat.ts` → `front-end/src/api/chat.ts` → 已登录的 `POST /api/v1/chat/completions` → `app/services/deepseek_service.py` → DeepSeek 官方 Chat Completions。

快速模式显式关闭 thinking，深度模式显式开启 thinking。前端分别接收最终答案与推理内容，并支持取消请求。失败直接显示错误，不再回退到模拟答案。

## 当前模型

| 用途 | 默认 API 模型 | 参数 |
| --- | --- | --- |
| 快速对话 | `deepseek-flash` | `thinking.type=disabled`, `reasoning_effort=none` |
| 深度推理 | `deepseek-v4-pro` | `thinking.type=enabled`, `reasoning_effort=high` |

用户可独立选择模型和快速/深度模式。模式切换时自动选择上表模型。旧模型 ID `deepseek-v3` / `deepseek-chat` 与 `deepseek-r1` / `deepseek-reasoner` 在后端映射到新模型，不会直接传给官方 API。模型选择器只展示本次接入的两个 DeepSeek 模型。价格不在前端硬编码为实时计费依据，管理和用量页面原有的展示数据尚未接入真实账单。

官方参考：[首次调用](https://api-docs.deepseek.com/)、[思考模式](https://api-docs.deepseek.com/guides/thinking_mode/)、[模型与计费](https://api-docs.deepseek.com/quick_start/pricing/)、[错误码](https://api-docs.deepseek.com/quick_start/error_codes/)。

## 本地配置

依赖已加入 `requirements.txt`。在 `back-end` 目录安装：

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

后端固定读取 `back-end/.env`，从项目根目录启动也能定位配置。新 Key 已填入该文件的 `DEEPSEEK_API_KEY` 并重启生效。以后更换 Key 也需重启后端；Windows 开发重载模式应完整停止父进程及其工作子进程，避免残留进程继续使用旧配置。完整配置模板见 `.env.example`：

```dotenv
DEEPSEEK_API_KEY=
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-flash
DEEPSEEK_REASONING_MODEL=deepseek-v4-pro
DEEPSEEK_TIMEOUT=120
DEEPSEEK_MAX_RETRIES=1
DEEPSEEK_MAX_TOKENS=8192
DEEPSEEK_REASONING_EFFORT=high
```

输出上限包含推理 token；复杂问题遇到上限时可调高 `DEEPSEEK_MAX_TOKENS`。Key 为空时后端仍能启动，对话返回明确的 HTTP 503。`DEEPSEEK_TIMEOUT` 是 SDK 网络操作超时，不是整次生成的总时长上限。

密钥仅保存在后端 `.env`，前端无需 Key。`front-end/.env` 当前的 `VITE_API_BASE_URL` 为空，开发时通过 Vite 的 `/api` 代理访问 `127.0.0.1:8000`。

## 验证命令

以下命令均在 `back-end` 目录执行。默认自检不访问网络，也不需要数据库：

```powershell
.venv\Scripts\python.exe -X utf8 scripts/check_deepseek.py
.venv\Scripts\python.exe -X utf8 scripts/check_deepseek.py --mode deep
.venv\Scripts\python.exe -X utf8 -m pytest tests/test_deepseek.py -q
.venv\Scripts\python.exe -X utf8 -m pytest tests/test_database_ping.py -q
```

新 Key 填入并重启后，用真实调用验证两种模式（会产生少量模型用量）：

```powershell
.venv\Scripts\python.exe -X utf8 scripts/check_deepseek.py --live
.venv\Scripts\python.exe -X utf8 scripts/check_deepseek.py --live --mode deep
```

前端测试与构建，在 `front-end` 目录执行：

```powershell
npm run test:chat
npm run type-check:chat
npm run build-only
npm run build
```

网页请求仍使用项目原有的登录 JWT 与 MySQL 用户认证。本次已通过 HTTP 请求实际验证 Vite 代理、注册、登录和两种模式的 SSE 响应；尚未在浏览器内逐项点击验证推理展示、停止生成和连续追问，这些仍可作为界面验收步骤。

`GET /api/v1/chat/status` 需要登录，只检查本地配置是否存在；`configured=true` 不代表 Key 有效，`verified=false` 明确表示此接口不做真实验证。不返回 Key。

## 文档附件

附件解析沿用现有 Kimi 文件服务，纯文本对话不依赖 Kimi。上传文档仍需单独的 `KIMI_API_KEY`；拿到 DeepSeek Key 不会自动启用 Kimi 解析，也未迁移至 DeepSeek 新版文件 API。

## 本次验证结果及项目原有问题

- DeepSeek 后端离线测试 22 项通过；连同现有邮件发送与邮箱校验测试，共 74 项通过。
- 新 Key 独立联网自检：`deepseek-flash` 快速模式和 `deepseek-v4-pro` 深度模式均成功返回内容。
- 运行中的应用联调：通过 `http://127.0.0.1:5173/api/v1` 真实注册临时账号、连续三次登录、读取已认证的聊天配置，再分别请求快速/深度对话。两种模式均回答 `17×19=323`，收到成功结束标记；快速模式无推理内容，深度模式返回 60 字符推理内容。测试账号已删除，未输出 Key 或 JWT。
- 联调复现并修复 SQLAlchemy 2.0.35 与当前 MySQL 驱动环境的连接池健康检查兼容问题：第二次复用连接时原先抛出 `ping() missing ... reconnect`，阻断登录。将 SQLAlchemy 固定升级至 2.0.58，保留连接池健康检查；新增驱动适配回归测试，真实数据库连续三次连接复用通过。相关后端测试合计 75 项通过，`pip check` 通过。
- 前端流式测试 7 项通过，覆盖 UTF-8/SSE 跨分块、推理/答案分离、HTTP 与流中错误、取消及截断连接。
- Vite 生产打包通过。打包仍有项目原有的大 chunk 提示。
- `npm run build` 的全项目类型检查仍有原有错误，涉及文档 API 类型、表单 props、忘记密码接口、管理页面等；使用 `npm run type-check:chat` 可单独检查本次接入涉及的 TypeScript 模块。修正了 `FloatModal.vue` 注释中 glob 字符意外结束块注释的语法错误，以便类型检查继续报告真实问题。
- 扩展运行现有安全测试时，`test_token_contains_jti` 失败：JWT 的 `jti` 使用时间戳，连续签发可能相同。本次未改动认证实现。
- 已完成上述需要 MySQL 的真实登录和聊天接口联调；未执行全量数据库集成测试，也未完成浏览器界面逐项验收。
