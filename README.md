# SmartOffice AI

基于 Vue 3、TypeScript、FastAPI 和 MySQL 的 AI 办公助手，包含前后端源码、测试、产品需求、技术路线与界面原型。

## 功能与项目状态

- 用户注册、登录、JWT 会话与个人资料管理。
- DeepSeek 流式对话、Markdown 渲染与思考过程展示。
- 文档上传、Kimi 文本解析与带附件的对话。
- 桌面端及移动端页面，以及设置、模型管理、语音和绘图等页面原型。

这是持续开发中的项目。页面和产品需求中展示的能力不代表均已完成后端接入；语音、绘图、订阅等功能应以实际代码为准。

## 目录

| 路径 | 内容 |
| --- | --- |
| `front-end/` | Vue 3 + Vite + TypeScript 前端，含依赖锁文件 |
| `back-end/` | FastAPI 后端、数据库模型、脚本和测试 |
| `项目技术路线/` | 认证、退出登录、模型接入和文档解析流程 |
| `stitch_unified_web_ui_design/` | 界面 HTML 原型和截图 |
| `changes/` | 需求、设计和开发记录 |
| `AI项目开发/` | 原有嵌套目录中的补充代码；运行入口使用根目录下的前后端 |
| `2-产品需求文档（PRD）.md` | 完整产品需求 |
| `5-SmartOffice_AI_高保真原型页面描述清单_v1.0.0.md` | 页面描述清单 |

## 本地运行

需要 Python 3.11+、Node.js 22.18+（22.x）或 24.12+、npm，以及可连接的 MySQL。建议使用 Node.js 24。

### 1. 获取项目

```bash
git clone https://github.com/erxcjvl12/smartoffice-ai.git
cd smartoffice-ai
```

### 2. 配置并启动后端

```bash
cd back-end
python -m venv .venv
```

Windows PowerShell：

```powershell
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
```

macOS / Linux：

```bash
source .venv/bin/activate
cp .env.example .env
```

```bash
python -m pip install -r requirements.txt
```

编辑 `back-end/.env`，填写自己的 `MYSQL_*` 数据库连接信息，并生成独立的 `APP_SECRET_KEY`：

```bash
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

需要 AI 对话时配置 `DEEPSEEK_API_KEY`，需要文档解析时配置 `KIMI_API_KEY`；邮件发送配置参见后端说明。密钥只放在后端本地环境文件中。

```bash
python -X utf8 scripts/init_db.py
python -X utf8 -m app.main
```

后端默认地址为 `http://127.0.0.1:8000`，接口文档为 `/docs`，健康检查为 `/health`。

### 3. 启动前端

另开终端，从项目根目录执行：

```bash
cd front-end
npm ci
```

将 `front-end/.env.example` 复制为 `front-end/.env`，然后执行：

```bash
npm run dev
```

前端默认地址为 `http://localhost:5173`。开发脚本会清理占用 5173 端口的进程；也可以使用 `npx vite` 直接启动。

## 验证

前端：

```bash
cd front-end
npm run test:chat
npm run build
```

后端（先激活虚拟环境）：

```bash
cd back-end
python -m pytest tests/test_security.py tests/test_email_validator.py tests/test_email_service.py tests/test_deepseek.py tests/test_database_ping.py
```

这组测试使用本地计算与模拟服务，不需要真实模型请求或数据库。其余认证和预留接口测试包含早期接口约定，需要结合当前数据库和接口实现核对后执行。

详细配置参见 [后端说明](back-end/README.md) 和 [DeepSeek 接入说明](back-end/DEEPSEEK_SETUP.md)。部分历史文档描述的是开发时的设计，以实际源码和根目录说明为准。

### 首次开源验证记录（2026-12-10）

| 检查 | 结果 |
| --- | --- |
| `npm run test:chat` | 7 项全部通过 |
| `npm run build-only` | Vite 打包成功，存在较大资源包提示 |
| `npm run build` | 未通过：现有 Vue / TypeScript 类型错误，涉及接口返回类型、可空值、组件属性等 |
| 上述后端测试命令 | 93 项通过，1 项失败：`TestJWT::test_token_contains_jti`，当前 JWT 实现与测试对 `jti` 的约定不一致 |

本次验证使用已有本地依赖环境，未执行数据库集成测试或真实模型、邮箱服务调用。完整类型检查通过前，`build-only` 只能验证资源打包。

## 公开文件范围

仓库包含源码、配置模板、测试脚本、依赖声明、设计文档和原型资源。本地 `.env`、密钥、数据库文件、上传数据、日志、依赖目录、构建产物及测试响应文件由 `.gitignore` 排除。安装依赖并配置自己的环境后运行项目。

## 许可证

项目采用 [MIT License](LICENSE)。第三方依赖及外部素材遵循各自的许可证和使用条款。
