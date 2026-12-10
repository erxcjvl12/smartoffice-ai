---
name: SmartOffice AI Astral
colors:
  surface: '#12121d'
  surface-dim: '#12121d'
  surface-bright: '#383845'
  surface-container-lowest: '#0d0d18'
  surface-container-low: '#1b1a26'
  surface-container: '#1f1e2a'
  surface-container-high: '#292935'
  surface-container-highest: '#343440'
  on-surface: '#e3e0f1'
  on-surface-variant: '#c7c4d7'
  inverse-surface: '#e3e0f1'
  inverse-on-surface: '#302f3b'
  outline: '#908fa0'
  outline-variant: '#464554'
  surface-tint: '#c0c1ff'
  primary: '#c0c1ff'
  on-primary: '#1000a9'
  primary-container: '#8083ff'
  on-primary-container: '#0d0096'
  inverse-primary: '#494bd6'
  secondary: '#d0bcff'
  on-secondary: '#3c0091'
  secondary-container: '#571bc1'
  on-secondary-container: '#c4abff'
  tertiary: '#4ae176'
  on-tertiary: '#003915'
  tertiary-container: '#00a74b'
  on-tertiary-container: '#003111'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#e1e0ff'
  primary-fixed-dim: '#c0c1ff'
  on-primary-fixed: '#07006c'
  on-primary-fixed-variant: '#2f2ebe'
  secondary-fixed: '#e9ddff'
  secondary-fixed-dim: '#d0bcff'
  on-secondary-fixed: '#23005c'
  on-secondary-fixed-variant: '#5516be'
  tertiary-fixed: '#6bff8f'
  tertiary-fixed-dim: '#4ae176'
  on-tertiary-fixed: '#002109'
  on-tertiary-fixed-variant: '#005321'
  background: '#12121d'
  on-background: '#e3e0f1'
  surface-variant: '#343440'
  card-bg: '#1A1A2E'
  border-base: '#2D2D44'
  hover-overlay: '#252542'
  text-primary: '#E8E8ED'
  text-secondary: '#A0A0B8'
  status-warning: '#F59E0B'
  status-error: '#EF4444'
typography:
  headline-lg:
    fontFamily: inter
    fontSize: 28px
    fontWeight: '700'
    lineHeight: 34px
    letterSpacing: -0.02em
  headline-lg-mobile:
    fontFamily: inter
    fontSize: 24px
    fontWeight: '700'
    lineHeight: 32px
    letterSpacing: -0.02em
  headline-md:
    fontFamily: inter
    fontSize: 18px
    fontWeight: '600'
    lineHeight: 25px
    letterSpacing: -0.01em
  body-md:
    fontFamily: inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 22px
  body-sm:
    fontFamily: inter
    fontSize: 12px
    fontWeight: '400'
    lineHeight: 18px
    letterSpacing: 0.01em
  button:
    fontFamily: inter
    fontSize: 14px
    fontWeight: '500'
    lineHeight: 14px
    letterSpacing: 0.02em
  code:
    fontFamily: jetbrainsMono
    fontSize: 13px
    fontWeight: '400'
    lineHeight: 21px
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  space-1: 4px
  space-2: 8px
  space-3: 12px
  space-4: 16px
  space-6: 24px
  space-10: 40px
  space-12: 48px
---

## 品牌与风格

设计系统旨在为 **SmartOffice AI** 打造一个专业、前卫且极具科技感的智能办公环境。目标用户是追求效率、频繁与人工智能交互的企业职员与开发者。

### 视觉风格：深邃极客 (Cyber-Professional)
本设计系统采用 **Corporate / Modern** 与 **Minimalism** 的融合，辅以微妙的 **Glassmorphism**（毛玻璃）特效。

- **沉浸式体验**：以深邃的“午夜蓝”作为背景基调，消除视觉干扰，使用户专注于 AI 生成的内容。
- **智能感**：通过高饱和度的 Indigo 品牌色和流动渐变，强化产品的“智慧”属性。
- **秩序美**：严格的 4px 栅格系统和宽裕的留白，确保在复杂的多模态交互中依然保持界面整洁。
- **情感反馈**：UI 应当唤起用户“高效、可靠、前瞻”的心理感受。

## 颜色

色彩体系以深色模式为核心，通过色值之间的微妙差异构建层级。

- **品牌色 (Brand Palette)**：主色使用 `Brand Primary` (#6366F1)，象征专业与逻辑；辅助色 `Brand Secondary` (#8B5CF6) 用于点缀和高阶功能（如 VIP）。
- **背景层级 (Surface Palette)**：
    - `Level 0`: `#0F0F1A` (页面基底)
    - `Level 1`: `#1A1A2E` (卡片、消息容器)
    - `Level 2`: `#252542` (悬停态、嵌套组件)
- **文字层级**：主要文本使用近白色的 `#E8E8ED` 以保证可读性；次要说明使用 `#A0A0B8` 降低视觉权重。
- **状态色**：遵循国际通用惯例，但在深色背景下进行了明度增强，以确保无障碍对比度。

## 字体

字体系统通过 **Inter** 与 **JetBrains Mono** 的组合，兼顾了 UI 的人文亲和力与技术的严谨性。

- **UI 字体 (Inter)**：作为主要交互字体，其在中英文混排下均有出色表现。大标题采用更紧凑的字间距 (-0.02em) 以增强视觉冲击力。
- **代码字体 (JetBrains Mono)**：专为 AI 生成的代码块、逻辑推理过程 (Chain of Thought) 和技术数据设计，确保等宽特性下的高辨识度。
- **响应式规范**：在移动端，大标题会自动缩减至 24px，以适应窄屏显示。

## 布局与间距

本系统采用 **4px 基准单位** 的响应式流式布局。

- **布局模型**：
    - **桌面端**：推荐 12 列栅格，24px 槽宽 (Gutter)，两侧安全留白不低于 40px。
    - **侧边栏**：固定宽度 (280px)，用于导航和历史记录。
    - **内容区**：流式自适应，但建议设置最大宽度 (如 1200px) 以防止文本行长过长影响阅读。
- **间距策略**：
    - 内部元素（图标与文字、标签内边距）多使用 `space-1` 或 `space-2`。
    - 独立组件（输入框、按钮）使用 `space-3`。
    - 容器外边距（卡片内边距、消息间距）统一使用 `space-4`。

## 高度与深度

在深色模式下，我们避免使用过于强烈的黑色阴影，而是采用“亮度提升”与“有色发光”来构建层级。

- **基础平面**：背景色为 `#0F0F1A`。
- **浮动容器 (Level 1)**：如卡片和对话框，背景色提升至 `#1A1A2E`，并带有一层极其纤细的 `#2D2D44` 描边。
- **交互光效**：
    - **消息气泡**：主要用户消息气泡应用 `0 2px 8px rgba(99, 102, 241, 0.2)` 的蓝色晕染阴影，使其在视觉上浮于 AI 回复之上。
    - **模态窗口**：使用 `0 8px 32px rgba(0, 0, 0, 0.4)` 的强阴影，配合背景的高斯模糊 (Backdrop Blur: 12px)，切断背景干扰。
- **焦点状态**：输入框或按钮获取焦点时，使用 `0 0 0 3px rgba(99, 102, 241, 0.15)` 的光晕扩散效果。

## 形状

本系统采用偏圆润的形状语言，以抵消科技感带来的冷峻。

- **标准半径 (8px)**：适用于按钮、输入框、下拉菜单项。
- **容器半径 (12px - 16px)**：对话气泡使用 12px，主要功能卡片及弹窗统一使用 16px (XL)。
- **特殊形状**：头像与状态指示灯（在线/忙碌）始终保持全圆角 (Pill-shaped)。
- **边框规范**：默认使用 1px 实线描边。当元素被选中时，边框加粗至 2px 或 3px，颜色切换为品牌主色。

## 组件规范

### 按钮 (Buttons)
- **主要按钮**：使用 `Brand Gradient` 背景，白色文字，Hover 时渐变色明度提升。
- **次要按钮**：`Level 2` 背景色，`#E8E8ED` 文字，保持低调但可交互。

### 输入字段 (Input Fields)
- 容器使用 `radius-xl` (16px)，内边距 `space-3`。
- 占位符颜色使用 `#6B6B80`。

### AI 交互组件
- **消息气泡**：
    - 用户气泡：带蓝色阴影，右对齐。
    - AI 气泡：无阴影，仅通过 `#1A1A2E` 背景区分，左对齐。
- **思考状态 (Thinking)**：使用带有微光的进度条或脉冲动画，强调 AI 正在逻辑推理。

### 卡片 (Cards)
- 统一使用 `radius-xl` (16px) 圆角。
- 背景色为 `#1A1A2E`，Hover 时可切换为 `#252542` 以提供反馈。

### 列表与选择
- 选中态使用 `#3E3E5E` 背景，并辅以左侧 3px 的品牌色指示条。