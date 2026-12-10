# SmartOffice AI — Vue3 高保真重构收尾计划

> 工作目录：`d:\AI项目开发\front-end\`
> 设计规范：`d:\AI项目开发\5-SmartOffice_AI_高保真原型页面描述清单_v1.0.0.md`
> 原型资源：`d:\AI项目开发\stitch_unified_web_ui_design\`

---

## 一、当前进度盘点

经过前序阶段，已交付的页面（按 P 编号）：

| 阶段 | 状态 | 内容 |
|------|------|------|
| 设计 Tokens | ✅ | `styles/tokens.css`（颜色/字体/间距/圆角/阴影/动效 13.2） |
| 1. 全局组件 | ✅ | AppHeader / AppSidebar / RightPanel / ChatComposer / ModelSelector / SuggestionPanel / Lightbox / EmptyState / MarkdownRenderer / ToastContainer / UiIcon / ActionSheet / Modal / FormField / Skeleton / VoiceMessageBar |
| 2. 认证页 | ✅ | Login / Register / ForgotPassword |
| 3. 主对话 | ✅ | chat/Conversation、chat/Empty |
| 4. 语音 | ✅ | voice/VoiceInput |
| 5. 图片 | ✅ | image/Painting、image/Gallery |
| 6. 文档 | ✅ | document/Library、document/Detail、document/QA、document/Upload |
| 7. 搜索 | ✅ | search/Results |
| 8. 管理后台 | ✅ | admin/Layout、admin/Models、admin/AddModel、admin/Usage |
| 9. 设置中心 | 🟡 部分 | 已完成 Profile / Theme / Notifications / Layout；**缺 Usage、Security、Subscription**（router 已挂） |
| 10. 移动端 | ❌ 缺 | 缺 MobileLayout + BottomNav + 3 个移动页 + 路由 |
| 11. 测试 | ❌ 缺 | type-check / build / 视觉对比 |

---

## 二、本次计划范围（仅 3 个收尾阶段）

> 范围遵循"只做必需，不做扩展"原则。

### 阶段 A：补齐设置中心 3 页（11.x 规格 → §11）

路由已有但视图文件缺失，需新建：

1. **`front-end/src/views/settings/Usage.vue`** — 我的用量
   - 顶部 KPI 卡：今日调用 / 今日 Tokens / 今日费用 / 配额余量（仿 admin/Usage 但只显示当前用户）
   - 折线图（复用 `admin/Usage` 的 SVG 思路；7/30/90 切换）
   - 模型分布饼图（仅本人使用过的模型）
   - 详细表格：日期 / 调用次数 / 输入 Tokens / 输出 Tokens / 费用
   - 设计 Token：KPI 大数字 28px/700，卡片 padding 24px，圆角 radius-lg

2. **`front-end/src/views/settings/Security.vue`** — 安全
   - 密码修改（当前密码、新密码、确认新密码，3 个输入框 + 强度指示条）
   - 两步验证：开关 + 描述 + 绑定方式
   - 登录设备列表：表格（设备/位置/时间/当前/操作"登出"）
   - 注销账号按钮：危险样式（红边 + 文字 `#EF4444`），需要二次确认 Modal
   - 复用 `components/Modal.vue`、`useUiStore.pushToast`

3. **`front-end/src/views/settings/Subscription.vue`** — 订阅
   - 顶部当前计划卡：用户角色（vip / admin / free），到期时间，配额条
   - 计划对比表：免费 / VIP / 企业三栏，每栏含价格、特性勾选、CTA 按钮（高亮当前）
   - 发票/账单历史列表（简单表）
   - 风格沿用 admin 的浅色卡片样式 + 品牌渐变强调当前计划

### 阶段 B：移动端适配（§12，P-021 / P-022 / P-023）

1. **`front-end/src/layouts/MobileLayout.vue`**
   - 单栏布局，`max-width: 428px`，`min-width: 320px`，居中
   - 顶部简化 Header（56px，Logo + 模型选择器 + 头像）
   - 底部 BottomNav 固定
   - 仅在窗口宽度 < 768px 时由 `App.vue` / 路由 meta 切换

2. **`front-end/src/components/mobile/BottomNav.vue`**
   - 4 项：💬 对话 / 📄 文档 / 🖼 图片 / ⚙ 设置
   - 高度 64px，图标 24px，文字 10px
   - 选中态：颜色 `#6366F1`，图标 scale(1) ↔ active scale(0.9) 100ms
   - 监听 `route.name` 自动高亮（用 Pinia 的 ui store 加 `mobileTab` 即可，或基于 `route.path` 前缀）

3. **`front-end/src/views/mobile/Home.vue`（P-021）**
   - 顶部 Header（继承 MobileLayout）
   - 2×2 能力网格（对话/文档/图片/搜索）
   - 示例问题列表（3-4 条预设，点击后跳到 chat）
   - 底部输入框（48px 高，附件 + 语音 + 发送 32px 圆形品牌渐变按钮）

4. **`front-end/src/views/mobile/Chat.vue`（P-022）**
   - 顶部：← 返回 + 标题（最大 200px 单行截断，点击弹出会话信息 ActionSheet）
   - 消息列表（用户 85% / AI 95% 圆角如规格）
   - 操作栏简化版（👍👎📋）
   - 复用 `MessageBubbleUser` / `MessageBubbleAI`
   - 长按消息弹出 `ActionSheet`（复制 / 删除 / 重新生成）

5. **`front-end/src/views/mobile/Documents.vue`（P-023）**
   - 文档列表（单列 card，文件名 + 信息 + 状态）
   - 浮动上传 FAB：右下 24px 圆形 56px 品牌渐变，点击弹 ActionSheet（拍照/相册/文件）
   - 复用 `document/Library` 的 store 数据

6. **路由扩展** — `front-end/src/router/index.ts`
   ```ts
   {
     path: '/m',
     component: () => import('./layouts/MobileLayout.vue'),
     meta: { layout: 'mobile' },
     children: [
       { path: '', name: 'm-home', component: () => import('./views/mobile/Home.vue') },
       { path: 'chat', name: 'm-chat', component: () => import('./views/mobile/Chat.vue') },
       { path: 'docs', name: 'm-docs', component: () => import('./views/mobile/Documents.vue') },
     ],
   }
   ```
   桌面端访问 `/m/*` 也允许预览；移动端访问 `/` 时由 App.vue 根据 `window.innerWidth < 768` 自动重定向到 `/m`。

### 阶段 C：测试与视觉验证（§13）

1. **类型检查**
   ```bash
   cd d:\AI项目开发\front-end
   npm run type-check
   ```
   修复 vue-tsc 报错的隐式 any、缺失 import、props 类型。

2. **构建**
   ```bash
   npm run build
   ```
   修复 Vite 报的模块解析错误。

3. **视觉对比**
   - 启动 `npm run dev`，逐个路由截屏（建议用 Playwright/Chrome DevTools 移动端模拟）
   - 与 `stitch_unified_web_ui_design/` 下的 `screen.png` 对照：
     - 设置中心对比 `p_016/` `p_017/`
     - 移动端对比 `p_021/1/2/` 目录下若存在对应截图（仅文件名推断）
   - 关注：颜色 token、间距、圆角、阴影、字号

4. **响应式回归**
   - 1440 / 1280 / 1024 / 768 / 375 五个断点人工浏览核心页面
   - 确认侧边栏折叠、右侧面板、底部导航切换逻辑

---

## 三、关键文件改动清单

| 文件 | 操作 | 说明 |
|------|------|------|
| `front-end/src/views/settings/Usage.vue` | 新建 | 个人用量 |
| `front-end/src/views/settings/Security.vue` | 新建 | 安全设置 |
| `front-end/src/views/settings/Subscription.vue` | 新建 | 订阅计划 |
| `front-end/src/views/settings/Layout.vue` | 微调 | 确认宽度 200px（已符合） |
| `front-end/src/layouts/MobileLayout.vue` | 新建 | 移动端外壳 |
| `front-end/src/components/mobile/BottomNav.vue` | 新建 | 底部导航 |
| `front-end/src/views/mobile/Home.vue` | 新建 | 移动首页 P-021 |
| `front-end/src/views/mobile/Chat.vue` | 新建 | 移动对话 P-022 |
| `front-end/src/views/mobile/Documents.vue` | 新建 | 移动文档 P-023 |
| `front-end/src/router/index.ts` | 编辑 | 新增 `/m/*` 路由 |
| `front-end/src/App.vue` | 编辑 | 仅添加 window resize 监听；可选 |
| `front-end/src/stores/ui.ts` | 编辑 | 视需要加 `mobileTab` state |

不修改：tokens.css、全局组件、已完成视图。

---

## 四、约束与决策

- **样式**：严格使用 CSS 变量（`--bg-card` / `--text-primary` / `--space-4` 等），不引入新硬编码色值
- **复用优先**：MobileChat 复用 `MessageBubbleUser` / `MessageBubbleAI` / `ChatComposer`；MobileDocs 复用 `FileIcon` / document store
- **避免过度工程**：不重构已通过的代码；不引入新依赖；不写测试
- **响应式**：`@media (max-width: 768px)` 切换为移动布局
- **a11y**：移动端所有可点击元素加 `aria-label`，模态加 `role="dialog"`

---

## 五、执行步骤

1. 先补 `settings/Usage.vue` → `Security.vue` → `Subscription.vue`（确保设置中心 6 页齐全）
2. 创建 `MobileLayout.vue` + `BottomNav.vue`（先骨架后填充）
3. 创建 3 个移动页（Home → Chat → Documents）
4. 更新 `router/index.ts` 注册 `/m/*`
5. 跑 `npm run type-check` → 修错
6. 跑 `npm run build` → 修错
7. 启动 dev，逐页对照 `screen.png`

---

## 六、验证标准

- ✅ `npm run type-check` 通过，零 error
- ✅ `npm run build` 通过，生成 `dist/`
- ✅ 桌面端 6 个设置页 + 8 个主功能页可正常浏览，样式 token 一致
- ✅ 移动端 3 个页面在 375px 宽下无横向滚动条，BottomNav 固定
- ✅ 5 个响应式断点下无布局塌陷
- ✅ Toast / Modal / Lightbox 等全局交互正常
