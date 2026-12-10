# SmartOffice AI — Vue3 1:1 原型重构计划（续）

> **文档性质**：本文档为会话连续性计划文件。`front-end` 中阶段 0~4（基础设施 / 布局 / 通用组件 / Store / 路由+认证）已落地完成。本计划聚焦剩余 6 个阶段的实施步骤。

---

## 0. 任务摘要

将 `d:\AI项目开发\front-end` 中的现有 Vue3 + Vite + TypeScript + Pinia + Vue Router 项目，**完全重构**为严格符合 `d:\AI项目开发\5-SmartOffice_AI_高保真原型页面描述清单_v1.0.0.md` 规格、并以 `d:\AI项目开发\stitch_unified_web_ui_design` 内 18 个原型 HTML / PNG 为视觉基准的 1:1 高保真实现。最终输出需在桌面端 (≥1280px) 与移动端 (<768px) 全部 18 个高保真页面上达到**像素级**匹配，并具备完整交互。

---

## 1. 当前现状分析

### 1.1 已完成（阶段 0~4 ✅）
| 项 | 状态 | 文件 |
|---|---|---|
| 设计 Token 系统 | ✅ | `src/styles/tokens.css`, `global.css`, `markdown.css` |
| 入口注册 pinia+router | ✅ | `src/main.ts`, `App.vue` |
| 6 个业务 Store + mock | ✅ | `src/stores/{user,chat,model,document,settings,ui}.ts` |
| 9 个布局组件 | ✅ | `AppHeader / AppSidebar / RightPanel / ChatComposer / CapabilityGrid / SuggestionPanel / ModelSelector / UiIcon / DefaultLayout` |
| 12 个通用业务组件 | ✅ | `MessageBubbleAI / MessageBubbleUser / MarkdownRenderer / VoiceMessageBar / Modal / ToastContainer / Lightbox / Skeleton / EmptyState / SourceCard / ActionSheet / FormField` |
| 完整路由（22 路由） | ✅ | `src/router/index.ts`（含守卫） |
| 认证 3 页 + 404 | ✅ | `views/auth/{Login,Register,ForgotPassword}.vue`, `views/NotFound.vue` |

### 1.2 未完成（待实施）
router 已声明但 `views/{chat,voice,image,document,search,admin,settings,mobile}` 目录完全空缺，**直接 import 会导致运行时白屏**。剩余 6 个阶段目标：补齐全部页面 + 移动端独立布局 + 像素级验证。

### 1.3 规范要点（来自 spec v1.0.0 第 4~12 章）
- **对话**（P-003/004）：能力卡片 2×3 / 示例问题列表 / 用户/AI 气泡（用户右侧 70% 宽、玻璃面板模糊、AI 80% 宽带 thinking chain）
- **语音**（P-005）：圆形麦克风 + 24 个波形条 + 计时器 + 松手发送
- **图片**（P-006/ai_p_006）：提示词 textarea + 风格 6 选项 + 尺寸 4 选项 + 历史缩略图
- **文档**（P-008~011）：文件夹 + 文件列表表格 + 上传浮层 + 详情 + 引用问答
- **搜索**（P-012）：来源卡片 5 条 + 引用标注
- **管理后台**（P-013~015，**浅色主题** #F8F9FB）：模型表格 + 添加弹窗 + ECharts 图表
- **设置**（P-016~020）：200px 左侧菜单 + 右侧表单
- **移动端**（P-021~023）：底部 4 项导航 + 浮动按钮 + 全屏页面

---

## 2. 关键决策与约束

### 2.1 复用原则
1. **完全复用现有 Token / 组件 / Store**——不重写已落地代码，直接通过 props / slot 组合出新页面
2. **所有页面均使用 `DefaultLayout`**（桌面）或 `MobileLayout`（移动）作为外层容器
3. **图标统一通过 `<UiIcon name="..." />`**，无新增自绘 SVG
4. **所有色彩 / 间距 / 圆角 / 阴影必须用 CSS 变量**，禁止硬编码
5. **mock 数据集中在 store**，组件中无随机生成（便于调试）

### 2.2 视觉一致性原则
- 每个页面落地前必读 `stitch_unified_web_ui_design/p_xxx/code.html` 与 `screen.png`
- 容器宽度使用设计稿中量出的 `max-width: 720px` 等具体值
- 关键交互态（hover/active/focus/disabled）必须全部按规范 13.1 实现
- 移动端页面**必须独立实现**，禁止只靠 `media query` 把桌面页折叠

### 2.3 风险与缓解
| 风险 | 缓解 |
|---|---|
| 页面数量多（18 页）易遗漏 | 每个阶段结束后运行 `npm run type-check` 立即发现 |
| 管理后台浅色主题易污染全局 | 通过 `<html class="theme-light">` 隔离 CSS 变量，admin/layout 单独挂载 |
| 移动端组件需另写 | 独立 `views/mobile/*.vue` 目录，避免 desktop 组件 `v-if` 分支 |
| ECharts 增加包体积 | 阶段 7 才安装，按需 import 折线图 + 饼图 |
| 引用 Material Symbols 字体体积 | 已在 index.html 引入 CDN，无需额外处理 |

---

## 3. 实施计划

### 阶段 5：主对话 + 语音 + 图片（**P0**）

> 涉及原型：P-003（空状态） / P-004（深度模式对话） / P-005（语音输入） / P-006（图片理解） / ai_p_006（AI 绘画） / 图片画廊

#### 5.1 Chat 空状态页 — P-003
**新建** `src/views/chat/Empty.vue`（注：路由 `chat-empty` 指向此处，根路径 `chat` 默认进入空状态）

**视觉规格**（来自 spec 4.1 + p_003/code.html）：
- 容器：max-width 720px，居中，padding-top 10vh
- 顶部：48×48 品牌渐变 Logo（"S" 字符或 rocket_launch 图标）+ "你好，我是 SmartOffice AI" 24px 600 + "你的智能办公助手，支持以下能力：" 14px
- 能力卡片：2 列 × 3 行 grid，gap 16px；卡片 200×120、bg `#1A1A2E`、border 1px `#2D2D44`、radius-xl、padding 20px、flex column 居中
  - 6 个能力：`智能对话 💬`（紫 `#6366F1`）、`图片理解 🖼`（紫 `#8B5CF6`）、`文档解析 📄`（蓝 `#3B82F6`）、`联网搜索 🌐`（绿 `#10B981`）、`快速模式 ⚡`（橙 `#F59E0B`）、`深度模式 🔍`（蓝 `#3B82F6`）
  - 图标 32px，标题 14px 600，描述 12px secondary
  - Hover：bg `#252542`、border `#6366F1`、translateY(-4px)、shadow 悬浮
- 分隔线：margin-top 40px，宽 60%，1px solid `#2D2D44`
- "💡 你可以这样问我：" 14px secondary
- 示例问题列表：flex column，gap 12px，max-width 600px
  - 6 个示例（来自 p_003）："🚀 帮我写一份产品发布会周报"、"📊 总结 Q2 财务报告的核心数据"、"💡 头脑风暴：智能办公助手的创新功能"、"📝 帮我起草一封项目延期通知邮件"、"🔍 深度分析最新的 AI 行业趋势"、"📄 解析这份 PDF 合同的关键条款"
  - 按钮：width 100%、padding 14px 20px、bg `#1A1A2E`、border `#2D2D44`、radius-lg、文字 14px 左对齐、icon 18px 居左
  - Hover：bg `#252542`、border `#6366F1`
  - 点击：触发 `chat.createSession()` + `chat.addUserMessage()` + 自动切到 `Conversation.vue`

**集成**：通过 `CapabilityGrid`（已有）+ `SuggestionPanel`（已有）组合，逻辑写在本页面。

#### 5.2 Chat 对话页 — P-004
**新建** `src/views/chat/Conversation.vue`

**结构**：
- 顶部模式条（与 P-004 一致）：左上"深度模式 🔍"标签 + 模式切换按钮（快速/深度）+ 联网搜索开关 + 模型选择器触发器
- 中间消息流（垂直滚动，max-width 900px 居中）：
  - 用户消息：右侧对齐，max-width 70%，bg secondary-container 渐变，rounded-2xl rounded-tr-sm，padding 16px，shadow `0 2px 8px rgba(99, 102, 241, 0.2)`
  - AI 消息：左侧对齐，max-width 80%
    - 头像 40×40 渐变方块 + psychology_alt 图标
    - Meta 行："深度模式 🔍" 绿字 + "• 耗时 4.2s" secondary
    - 思维链（仅 deep 模式）：`<details>` 折叠，bg surface-container-highest、border outline-variant、radius-lg，summary 显示 "已思考 3 步 · 用时 2.1s"，展开后渲染 markdown 内容
    - 内容区：调用 `MarkdownRenderer` 渲染，规格 4.2 中列出完整 Markdown 元素支持
    - 操作栏：复制 / 重新生成 / 👍 / 👎 / 分享，icon 16px secondary，hover primary
  - AI 思考中：渲染 `<Skeleton>` + "AI 正在思考..." 文字
  - 打字机效果：使用 `chat.streamingContent` + setInterval 逐步追加
- 底部 Composer（`ChatComposer` 组件已有），按规范 2.3 完整规格
- 流式响应：调用 `chat.streamResponse(messageId, fullText)` 模拟 AI 输出（前端 mock，不接后端）

**空状态 vs 对话页切换**：
- `chat.currentSessionId === null` 或 `messages.length === 0` → 渲染 `<Empty>` 内嵌
- 否则 → 渲染消息流

#### 5.3 思维链组件
**新建** `src/components/chat/ThinkingChain.vue`（spec 4.2 + p_004 `<details>` 区域）

- props: `steps: { title: string; content: string; duration?: number }[]`、`defaultOpen?: boolean`
- 折叠面板：summary 显示总步数 + 用时；展开区每步用左 border 标识，标题 12px secondary，正文用 MarkdownRenderer
- 3 步示例："1. 解析问题意图" / "2. 搜索相关资料" / "3. 组织答案结构"

#### 5.4 语音输入页 — P-005
**新建** `src/views/voice/VoiceInput.vue`

- 路由 `/voice` 触发后弹出全屏覆盖（Modal 行为），点击外部关闭
- 中央：圆形 200×200 麦克风按钮，bg `rgba(239, 68, 68, 0.15)`，内圈 120×120 渐变红 `#EF4444` → `#F87171`，图标 `mic` 64px 白色
- 录音中：脉冲动画（scale 1→1.1→1，1.5s 循环）+ 24 个波形条（高度随机 8~48px，每 100ms 重置一次，渐变色红）
- 计时器：底部 "00:08" 28px 600
- 提示文字："松开发送，上滑取消"
- 操作按钮：底部"取消" / "发送录音" 两个文本按钮
- 点击发送：mock 转写文字 → 关闭浮层 → 调 `chat.addUserMessage(text)`

#### 5.5 AI 绘画页 — P-006 / ai_p_006
**新建** `src/views/image/Painting.vue`

- 左侧表单（width 360px，padding 24px）：
  - 提示词 textarea（rows 4，bg `#0F0F1A`，border `#2D2D44`，radius-lg，placeholder "描述你想要的图片..."）
  - 风格 grid（2×3）：写实 / 动漫 / 油画 / 水彩 / 素描 / 赛博朋克，每项含 icon + 名称，选中态 bg brand-soft border brand
  - 尺寸 grid（2×2）：1024×1024 / 1024×1792 / 1792×1024 / 1536×1536
  - 数量 stepper：1~4
  - 高级设置折叠面板：负向提示词、种子、引导系数
  - 大型"开始生成"按钮：width 100%、height 48px、品牌渐变
- 右侧结果区：
  - 空态：3×2 历史缩略图 grid（mock 已生成图片 6 张，使用 `https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image` 占位），每张 120×120 radius-lg
  - 生成中：占满区中央的加载动画（`Skeleton` 4×4 grid + "AI 正在创作... 32%" 进度文字）
  - 生成完成：主图 512×512 + 4 个变体缩略图横排，"下载" / "重新生成" / "应用到对话" 三个按钮

#### 5.6 图片画廊
**新建** `src/views/image/Gallery.vue`

- 顶部筛选条：搜索框 + 类型 chip（全部/写实/动漫/...）+ 排序（最新/最热）
- grid：3 列（移动端 2 列）image cards，gap 16px
- 每张卡片：aspect-ratio 1/1、radius-lg、悬浮显示放大 / 下载 / 删除按钮
- 点击图片：打开 `<Lightbox>`（组件已有），支持左右切换

#### 5.7 阶段 5 验证
- `npm run type-check` 0 错误
- 浏览器逐页打开 `/chat/empty`、`/chat`、`/voice`、`/image/painting`、`/image/gallery`，对比 screen.png
- 流式响应 30s 内可见打字机效果

---

### 阶段 6：文档 + 搜索（**P0**）

> 涉及原型：P-008（文档库） / P-009（上传） / P-010_1（详情） / P-010_2（变体） / P-011（QA） / P-012（搜索结果）

#### 6.1 文档库主页 — P-008
**新建** `src/views/document/Library.vue`

- 顶部：标题 "文档库" 18px 600 + 搜索框 + "上传文档" 按钮（品牌渐变）
- 左侧栏（width 200px）：文件夹列表（产品文档 12 / 财务报表 8 / 合同协议 5 / +新建文件夹）+ 全部文件 / 收藏 / 最近
- 右侧主区：
  - 存储进度条：标题 "存储空间" + 进度条（已用 2.4 / 5 GB，48%）+ 文字 secondary
  - 文件列表表格：columns = 复选框 / 名称（含 type icon + 名称）/ 大小 / 页数 / 状态徽章 / 上传时间 / 操作（更多菜单）
  - 状态徽章：parsed=绿、parsing=橙（带进度环）、pending=灰、failed=红
  - 行 hover：bg `#252542`
  - 点击行：跳 `/documents/:id`
- 空文件夹：显示 `<EmptyState icon="folder_open" title="文件夹为空" description="上传你的第一份文档开始" />`
- 工具栏：批量删除 / 移动 / 标签

#### 6.2 文档上传浮层 — P-009
**新建** `src/views/document/Upload.vue`（作为组件从 Library 触发，**也注册为路由** `/documents/upload` 以方便测试）

- 全屏遮罩 bg `rgba(0,0,0,0.7)` + 中央卡片 640×500，bg `#1A1A2E`，radius-2xl，padding 32px
- 标题 "上传文档" + 关闭按钮
- 拖放区：虚线边框，icon upload_file 64px secondary，文字"拖拽文件到此处或点击选择"
- 已选文件列表：每行 文件名 + 大小 + 进度条（parsing 中动态增长） + 暂停 / 取消按钮
- mock 上传过程：`document.uploadFile(file)` 触发模拟进度（每 200ms +10%，2s 完成解析）
- 底部"开始上传"主按钮（只在有选中文件时启用）

#### 6.3 文档详情 — P-010
**新建** `src/views/document/Detail.vue`（路由 `/documents/:id`）

- 三栏布局：
  - 左 240px：文档大纲（章节列表 mock 5~8 项，含"摘要"/"1. 引言"/"2. 条款"/...）+ 关联文档
  - 中间：当前页内容（mock PDF 文本块，5~8 段占位，bg `#0F0F1A`、padding 24px、radius-lg、scroll）
  - 右 280px：文档信息卡（类型/页数/段数/上传时间/上传人）+ "问答"按钮（跳 QA）+ "下载" / "分享" / "删除"按钮

#### 6.4 文档问答 — P-011
**新建** `src/views/document/QA.vue`（路由 `/documents/:id/qa`）

- 顶部：文档标题 + 段数徽章
- 主区：与 Chat 对话页布局相同（复用 `Conversation.vue` 的内部消息流），但：
  - 上下文标识："基于《采购合同.pdf》回答"，顶部 24px 高提示条
  - AI 回答下方渲染引用原文卡片：每条引用含"引用 1 [p.3]"标签 + 原文片段（bg surface-container-low、border-l 3px brand、padding 12px、radius-md）
  - 点击引用 → 跳转到 Detail 对应页
- 输入框：复用 `ChatComposer` 但 placeholder 改为 "基于此文档提问..."

#### 6.5 搜索结果 — P-012
**新建** `src/views/search/Results.vue`（路由 `/search`）

- 顶部：搜索词高亮 + 计数 "找到 128 条结果，耗时 0.42s" + 切换 tab（全部 / 文档 / 对话 / 图片 / 网页）
- 主体：5 张来源卡（`SourceCard` 组件已有）：
  - 每张：标题 18px（关键词高亮品牌色）+ URL 12px secondary + 摘要 14px + "引用 1 2 3" 标签
  - 右侧 80×80 缩略图（mock）
  - Hover：border `#6366F1`、上移 2px
- 展开更多：底部"加载更多"按钮或分页
- 点击来源卡：在主对话页引用此条

#### 6.6 文件类型图标
**新建** `src/components/document/FileIcon.vue`（props: `type: 'pdf' | 'doc' | ...`），按类型返回颜色化的图标

- pdf = 红 `#EF4444` + `picture_as_pdf`
- doc = 蓝 `#3B82F6` + `description`
- xls = 绿 `#22C55E` + `table_chart`
- ppt = 橙 `#F59E0B` + `slideshow`
- txt = 灰 `#6B6B80` + `article`
- image = 紫 `#8B5CF6` + `image`

#### 6.7 阶段 6 验证
- 文档库 → 上传 → 详情 → 问答 闭环流转
- 搜索结果关键词高亮
- 上传浮层进度条动画

---

### 阶段 7：管理后台（**P1 浅色主题**）

> 涉及原型：P-013（模型列表） / P-014（添加模型） / P-015（用量统计）

#### 7.1 后台布局
**新建** `src/views/admin/Layout.vue`

- **关键**：根级挂载 `<html class="theme-light">`（在 onMounted 中添加，onUnmounted 移除），使后台所有页面继承浅色变量
- 顶部 bar：56px 高、bg `#FFFFFF`、border-bottom `#E5E7EB`、左侧 Logo "Admin Console" + 右侧返回前台 / 通知 / 头像
- 左侧 nav：200px 宽、bg `#FFFFFF`、border-right `#E5E7EB`
  - 菜单：模型管理（active 状态）/ 用量统计 / 用户管理 / 系统设置
  - 每项：16px 图标 + 14px 文字 + active 态 bg `#EEF2FF` 文字 `#6366F1` border-l 3px `#6366F1`
- 主区：bg `#F8F9FB`、padding 32px

**关键 Token 覆盖**（在 `tokens.css` 中已存在 `.theme-light` 选择器）：
- bg-page: `#F8F9FB`
- bg-card: `#FFFFFF`
- bg-hover: `#F3F4F6`
- text-primary: `#111827`
- text-secondary: `#6B7280`
- border-base: `#E5E7EB`
- shadow-card: `0 1px 3px rgba(0,0,0,0.08)`

#### 7.2 模型管理列表 — P-013
**新建** `src/views/admin/Models.vue`

- 顶部："AI 模型管理" 24px 700 + "+ 添加模型" 按钮
- 健康状态卡片（3 列 grid）：总模型数 / 在线数 / 告警数
- 表格：列 = 名称（含彩色 provider dot）/ 提供商 / 类型 / 状态（绿点在线/灰点离线/红点告警）/ QPS / 价格 / 操作
- 行交互：hover bg `#F9FAFB`、操作（编辑/启用-停用/删除）
- 顶部"搜索 / 类型筛选 / 状态筛选"工具栏

#### 7.3 添加模型 — P-014
**新建** `src/views/admin/AddModel.vue`（也可作为 Modal 触发）

- 三步表单：基本信息 → 测试连接 → 高级配置
- Step 1：模型名称 / 提供商（下拉）/ 类型 / API Endpoint / API Key
- Step 2：点"测试连接"按钮 → loading → 成功/失败 toast → 成功显示响应时间
- Step 3：温度滑块（0~1）/ Top-P 滑块 / 最大 tokens / 系统提示词 textarea
- 底部"上一步 / 保存"按钮，保存后跳回 Models 列表

#### 7.4 用量统计 — P-015
**新建** `src/views/admin/Usage.vue`

- 顶部 3 张数据卡：本月调用次数 / 消耗金额 / 活跃用户，每张大数字 28px 700 + 副标题 + 环比涨跌（绿/红）
- 中部：折线图（ECharts）展示 30 天调用趋势
  - 安装：`npm i echarts vue-echarts`（按需）
  - 配置：深色 grid line、面积渐变、平滑曲线、tooltip 暗色背景
- 右侧：饼图（按模型分布）
- 底部：详细表格（按模型分组）— 名称 / 调用次数 / 输入 tokens / 输出 tokens / 费用 / 占比

#### 7.5 阶段 7 验证
- 切换到 `/admin/*` 时背景明显变浅
- 折线图、饼图正确渲染
- 表格交互（排序、筛选）响应

---

### 阶段 8：用户设置中心（**P1**）

> 涉及原型：P-016（个人资料） / P-017（主题） / P-018（通知） / P-019（安全） / P-020（订阅）

#### 8.1 设置布局
**新建** `src/views/settings/Layout.vue`

- 200px 左侧菜单 + 右侧内容（深色主题，沿用主应用风格）
- 菜单项：个人资料 / 主题外观 / 通知 / 用量 / 安全 / 订阅（每项 16px 图标 + 14px 文字）
- 菜单数据写在本组件：items = `[{name, icon, routeName, badge?}]`

#### 8.2 个人资料 — P-016
**新建** `src/views/settings/Profile.vue`

- 顶部：128×128 头像 + "更换头像"按钮 + 用户名 + 角色徽章（VIP 金色）
- 表单（两列）：用户名 / 邮箱 / 手机号 / 个人简介（textarea，rows 4）
- "保存修改"按钮（成功 toast）

#### 8.3 用量
**新建** `src/views/settings/Usage.vue`

- 个人级用量（区别于 admin）：本月调用 / 剩余额度 / 历史趋势（小折线图）

#### 8.4 通知 — P-018
**新建** `src/views/settings/Notifications.vue`

- 分组列表：桌面通知 / 邮件通知 / 站内推送 / 周报订阅 / 产品更新
- 每行：开关（toggle）+ 标题 + 描述 secondary

#### 8.5 主题 — P-017
**新建** `src/views/settings/Theme.vue`

- 主题卡（3 个，深色/浅色/跟随系统）：每个 280×180 缩略图 + 标题 + 选中态
- 强调色：5 个色块（紫/蓝/绿/橙/粉），点击即时切换
- 字体大小：滑块 12~18px，实时改变 body 字号
- 等宽字体：下拉选择 JetBrains Mono / Fira Code / SF Mono
- 动画：开关 + 减弱模式选项

#### 8.6 安全 — P-019
**新建** `src/views/settings/Security.vue`

- 修改密码（当前密码 + 新密码 + 确认）
- 二次验证开关 + 备用手机/邮箱
- 登录设备列表（含"登出"按钮）
- 注销账号（危险操作，二次确认 modal）

#### 8.7 订阅 — P-020
**新建** `src/views/settings/Subscription.vue`

- 当前套餐卡 + 续费日期 + 升级按钮
- 套餐对比表（3 列：免费 / VIP / 企业）
- 账单历史

#### 8.8 阶段 8 验证
- 主题切换：点击色块，主应用 accent 立即变化
- 字体滑块：body 字号实时变化
- 通知开关：state 持久化（localStorage）

---

### 阶段 9：移动端（**P0 独立实现**）

> 涉及原型：P-021（首页） / P-022（对话） / P-023（文档）

#### 9.1 移动布局
**新建** `src/layouts/MobileLayout.vue`（独立于 `DefaultLayout`）

- 检测 `window.innerWidth < 768` 自动切换（或通过路由 meta 强制）
- 结构：
  - 顶部 safe area（44px）+ Header 48px（汉堡菜单 + 标题 + 更多）
  - 主区：滚动内容
  - 底部 BottomNav 64px（fixed）+ 浮动按钮区域

#### 9.2 底部导航
**新建** `src/components/mobile/BottomNav.vue`

- 4 项：对话（`chat`）/ 文档（`folder`）/ 图片（`image`）/ 我的（`person`）
- 每项：图标 24px + 文字 10px，active 态文字 `#6366F1`、上方 2px 品牌色线
- 切换路由

#### 9.3 移动首页 — P-021
**新建** `src/views/mobile/Home.vue`（路由 `/m`）

- 顶部：汉堡 + "SmartOffice AI" + 头像
- Hero 渐变卡：欢迎语 + 当前模式 + 切换按钮
- 2×2 能力入口 grid：对话 / 文档 / 图片 / 设置（区别于桌面 2×3）
- 快捷提问列表（折叠）
- 浮动按钮：右下"+" 圆形新建对话

#### 9.4 移动对话 — P-022
**新建** `src/views/mobile/Chat.vue`（路由 `/m/chat`）

- 顶部简化：返回 + 标题 + 模型切换 + 更多
- 消息流：与桌面相同但 max-width 100%、气泡宽度自适应
- 长按消息：弹出 `<ActionSheet>`（复制/分享/删除）
- 底部 Composer：去掉多余按钮，只保留 textarea + 语音按钮 + 发送按钮

#### 9.5 移动文档 — P-023
**新建** `src/views/mobile/Documents.vue`（路由 `/m/documents`）

- 顶部：搜索 + 排序
- 列表：每行 文件 icon + 名称 + 大小 + 状态徽章（垂直堆叠）
- 点击行：底部弹出 ActionSheet（查看/下载/分享/删除）
- 右下浮动"+"上传按钮（点击直接调起文件选择）

#### 9.6 移动端路由扩展
**修改** `src/router/index.ts`：在 `path: '/'` 的 children 之前添加：
```ts
{
  path: '/m',
  component: () => import('./layouts/MobileLayout.vue'),
  meta: { requiresAuth: true, layout: 'mobile' },
  children: [
    { path: '', name: 'm-home', component: () => import('./views/mobile/Home.vue') },
    { path: 'chat', name: 'm-chat', component: () => import('./views/mobile/Chat.vue') },
    { path: 'documents', name: 'm-documents', component: () => import('./views/mobile/Documents.vue') },
  ],
}
```

#### 9.7 阶段 9 验证
- 在浏览器 devtools 切到 375px 宽度
- 底部导航切换 / 浮动按钮响应
- 长按消息弹 ActionSheet

---

### 阶段 10：测试与像素级验证（**P0 收尾**）

#### 10.1 类型检查
- `cd d:\AI项目开发\front-end && npm run type-check`
- 修复所有 TypeScript 错误

#### 10.2 构建
- `npm run build`
- 检查 dist 体积、warning

#### 10.3 视觉对比清单（18 页）
| 路由 | 原型 | 截图对比 |
|---|---|---|
| `/login` | p_001 | ✓ |
| `/register` | p_002 | ✓ |
| `/` 或 `/chat` | p_003 / p_004 | ✓ |
| `/voice` | p_005 | ✓ |
| `/image/painting` | ai_p_006 | ✓ |
| `/documents` | p_008 | ✓ |
| `/documents/upload` | p_009 | ✓ |
| `/documents/:id` | p_010_1 | ✓ |
| `/documents/:id/qa` | p_011 | ✓ |
| `/search` | p_012 | ✓ |
| `/admin/models` | p_013 | ✓ |
| `/admin/models/add` | p_014 | ✓ |
| `/admin/usage` | p_015 | ✓ |
| `/settings/profile` | p_016 | ✓ |
| `/settings/theme` | p_017 | ✓ |
| `/settings/notifications` | p_018 | ✓ |
| `/settings/security` | p_019 | ✓ |
| `/settings/subscription` | p_020 | ✓ |
| `/m` `/m/chat` `/m/documents` | p_021~023 | ✓ |

**对比方法**：使用 `browser_navigate` 打开页面，`browser_take_screenshot` 截图，与 `screen.png` 并排目视核对。

#### 10.4 交互验证（spec 13.1 全量）
- [ ] 模式切换：Toast + 自动选模型
- [ ] 搜索开关：颜色过渡 200ms
- [ ] 模型选择器：搜索过滤、分组、选中态
- [ ] 登录/注册/忘记密码：完整流程
- [ ] 对话：流式打字机、操作栏 Hover、思维链展开
- [ ] 语音：脉冲图标、波形动画、计时
- [ ] 文档：拖放高亮、进度条、状态标签
- [ ] 搜索：来源卡片、引用标注
- [ ] 管理后台：浅色主题正确切换
- [ ] 移动端：底部导航、长按 ActionSheet

#### 10.5 响应式 4 断点
- 1440px / 1280px / 768px / 375px
- 每个断点截 4~6 张关键页面

#### 10.6 无障碍
- 键盘 Tab 顺序
- ESC 关闭弹窗
- focus ring 可见
- `prefers-reduced-motion` 启用时动画消失

#### 10.7 修复迭代
- 记录每页差异（颜色 / 间距 / 字号 / 布局）→ 修复 → 重测
- 反复直到差异 < 5px

---

## 4. 实施步骤总览（执行顺序）

| # | 阶段 | 文件数 | 依赖 | 估计耗时 |
|---|---|---|---|---|
| 1 | 阶段 5 对话/语音/图片 | 7 新建 | 已完成 | — |
| 2 | 阶段 6 文档/搜索 | 6 新建 | 已完成 | — |
| 3 | 阶段 7 管理后台 | 4 新建 + 1 依赖 | 阶段 0 | — |
| 4 | 阶段 8 用户设置 | 7 新建 | 已完成 | — |
| 5 | 阶段 9 移动端 | 5 新建 + 1 路由 | 已完成 | — |
| 6 | 阶段 10 测试 | 报告 | 全部 | — |

**总文件改动量估计**：约 30+ 新建 + 1 路由修改 + 1 依赖安装

---

## 5. 假设与默认决策

1. **不引入后端**：所有数据使用前端 Mock（已在 `stores/*.ts` 集成）
2. **管理后台浅色主题**：通过 `<html class="theme-light">` 隔离，不污染主应用
3. **ECharts 按需引入**：`echarts/core` + 折线图 + 饼图，bundle 增量 < 200KB
4. **图标统一通过 UiIcon**：禁止在页面内嵌 Material Symbols 字符串（用组件包裹）
5. **不删除既有文件**：旧代码保留，无重构即无需迁移
6. **页面命名规范**：`views/{module}/{PageName}.vue`，组件名 PascalCase，文件名 PascalCase.vue
7. **每页完成后立即验证**：用 `browser_navigate` + `browser_take_screenshot` 截图对比

---

## 6. 验证步骤（执行完成后）

1. **类型检查**：`cd front-end && npm run type-check` 0 error
2. **构建**：`npm run build` 成功
3. **开发服务器**：`npm run dev`，浏览器逐一访问 18 个路由
4. **像素级对比**：用 `browser_take_screenshot` 截图，与 `stitch_unified_web_ui_design/p_xxx/screen.png` 并排目视比对
5. **响应式**：4 个断点截图确认
6. **无障碍**：键盘 Tab 走查、ESC 关闭弹窗、reduced-motion 复测
7. **交互脚本**：用 browser MCP 跑 10 项核心交互

---

## 7. 风险与开放问题

1. **页面数量依然较多**（18 页）：单轮交付可能 token 不足，**强烈建议**严格按阶段顺序执行，每个阶段结束都做一次 type-check
2. **浅色主题 token 覆盖**：需在 `tokens.css` 中确认 `.theme-light` 选择器下所有必要变量已定义（页面背景、文字、边框、阴影）
3. **ECharts 类型**：vue-echarts 2.x 与 vue 3.5 兼容性需验证
4. **移动端交互**：浏览器 MCP 模拟触摸事件有限，部分手势可能需手测

---

**计划版本**：v2.0（续）  
**最后更新**：2026-07-16  
**关联文档**：`5-SmartOffice_AI_高保真原型页面描述清单_v1.0.0.md`、`stitch_unified_web_ui_design/smartoffice_ai_astral/DESIGN.md`  
**已落地文件**：见第 1.1 节  
**待落地文件**：见第 3 节各阶段
