# AI智能办公助手（SmartOffice AI）
# 产品需求文档（PRD）

---

## 文档信息

| 项目 | 内容 |
|------|------|
| 产品名称 | SmartOffice AI 智能办公助手 |
| 版本号 | v1.0.0 |
| 文档状态 | 草案 / 评审中 / 已批准 |
| 编写日期 | 2026-07-13 |
| 编写人 | 产品经理 / 技术负责人 |
| 评审人 | 待填写 |
| 密级 | 内部机密 |

---

## 修订历史

| 版本 | 日期 | 修订人 | 修订内容 | 审批状态 |
|------|------|--------|----------|----------|
| v0.1 | 2026-07-13 | — | 初始版本，完成核心模块定义 | 草案 |
| v0.2 | 待填写 | — | 待补充 | — |
| v1.0 | 待填写 | — | 待补充 | — |

---

## 目录

1. [产品概述](#1-产品概述)
2. [目标用户与市场定位](#2-目标用户与市场定位)
3. [核心功能需求](#3-核心功能需求)
   - 3.1 AI智能对话模块
   - 3.2 AI图片理解与生成模块
   - 3.3 多格式文档上传与解析模块
   - 3.4 联网搜索功能模块
   - 3.5 快速模式与深度模式切换
   - 3.6 多模型API本地管理模块
4. [技术架构设计](#4-技术架构设计)
5. [数据模型设计](#5-数据模型设计)
6. [UI/UX设计规范](#6-uiux设计规范)
7. [API接口设计](#7-api接口设计)
8. [非功能需求](#8-非功能需求)
9. [安全与合规](#9-安全与合规)
10. [开发计划与里程碑](#10-开发计划与里程碑)
11. [风险评估与应对](#11-风险评估与应对)
12. [附录](#12-附录)

---

## 1. 产品概述

### 1.1 产品背景

随着大语言模型（LLM）技术的快速发展，AI智能助手已成为提升办公效率的核心工具。然而，当前市场上的AI办公工具存在以下痛点：
- **模型选择受限**：单一模型难以覆盖所有办公场景
- **多模态能力不足**：文本、图片、文档处理能力割裂
- **实时信息缺失**：无法获取最新网络信息
- **使用成本高**：缺乏模型管理与用量控制机制

### 1.2 产品定位

SmartOffice AI 是一款面向企业用户和高效能个人的**一站式AI智能办公助手平台**，通过整合国内主流大模型API，提供文本对话、图片理解、文档解析、联网搜索等核心能力，帮助用户实现办公效率的指数级提升。

### 1.3 产品愿景

> 打造国内最懂中文办公场景的AI智能助手，让每位用户都能以最低成本获得最优质的AI服务。

### 1.4 核心价值主张

| 价值维度 | 具体描述 |
|----------|----------|
| **多模型聚合** | 统一管理多个大模型API，智能路由选择最优模型 |
| **全模态覆盖** | 支持文本、语音、图片、文档的多模态交互 |
| **实时信息** | 联网搜索能力确保信息时效性 |
| **成本可控** | 模型用量统计与成本预警，避免超额支出 |
| **深度定制** | 支持企业私有化部署与模型微调 |

### 1.5 竞品分析

| 竞品 | 优势 | 劣势 | 我们的差异化 |
|------|------|------|-------------|
| DeepSeek Chat | 推理能力强，价格低 | 功能单一，无文档处理 | 多模型聚合+文档解析 |
| 通义千问 | 阿里生态，多模态 | 模型选择受限 | 开放模型管理+成本透明 |
| Kimi | 长文档处理强 | 无图片生成，无语音 | 全模态+语音交互 |
| 文心一言 | 中文理解好 | 生态封闭 | 开放API管理+多模型切换 |

---

## 2. 目标用户与市场定位

### 2.1 目标用户画像

#### 用户类型A：企业办公人员（核心用户）
- ** demographics**：25-40岁，一二线城市，本科及以上学历
- **职业**：行政、市场、产品、运营、法务、财务
- **痛点**：日报周报撰写、会议纪要整理、合同审查、数据分析、PPT制作
- **使用场景**：日常办公辅助、文档处理、信息检索
- **付费意愿**：中高（企业采购/部门订阅）

#### 用户类型B：知识工作者（高价值用户）
- **demographics**：30-45岁，科研人员、律师、咨询师、教师
- **痛点**：论文阅读、法律条文检索、研究报告撰写、多语言翻译
- **使用场景**：深度研究、长文档分析、专业领域问答
- **付费意愿**：高（个人订阅/专业版）

#### 用户类型C：技术开发人员（种子用户）
- **demographics**：22-35岁，程序员、技术博主、AI爱好者
- **痛点**：代码生成、技术文档阅读、API调试、算法优化
- **使用场景**：编程辅助、技术学习、模型对比测试
- **付费意愿**：中（开发者套餐）

### 2.2 用户旅程地图

```
[发现] → [注册] → [首次对话] → [文档上传] → [深度使用] → [付费转化] → [推荐传播]
  │        │         │           │           │           │           │
  ▼        ▼         ▼           ▼           ▼           ▼           ▼
搜索/推荐  手机号    体验快速    上传PDF      设置常用     订阅专业    分享邀请
口碑传播   验证码    模式问答    解析内容      模型        版套餐      码裂变
```

### 2.3 市场规模预估

| 指标 | 2026年预估 | 2027年预估 | 2028年预估 |
|------|-----------|-----------|-----------|
| 目标用户规模 | 500万 | 2000万 | 5000万 |
| 付费转化率 | 3% | 5% | 8% |
| ARPU（年） | ¥299 | ¥399 | ¥499 |
| 预估营收 | ¥450万 | ¥4000万 | ¥2亿 |

---

## 3. 核心功能需求

### 3.1 AI智能对话模块（F-001）

#### 3.1.1 功能概述

提供基于大语言模型的智能对话能力，支持文本输入、语音输入、流式输出、多轮会话管理，是产品的核心交互入口。

#### 3.1.2 用户故事

> **US-001**：作为企业办公人员，我希望通过自然语言与AI对话，快速获取工作建议，以便提高工作效率。
>
> **US-002**：作为知识工作者，我希望AI能够记住我们的对话上下文，进行多轮深入讨论，以便获得更精准的分析结果。
>
> **US-003**：作为移动端用户，我希望通过语音与AI交互，以便在通勤或会议中解放双手。

#### 3.1.3 功能清单

| 功能ID | 功能名称 | 优先级 | 描述 | 验收标准 |
|--------|----------|--------|------|----------|
| F-001-01 | 文本对话 | P0 | 用户输入文本，AI返回回答 | 支持Markdown渲染，响应时间<2秒 |
| F-001-02 | 流式输出 | P0 | AI回答逐字显示，支持停止生成 | SSE实现，首字延迟<1秒 |
| F-001-03 | 多轮会话 | P0 | 保持对话上下文，支持历史回溯 | 支持20轮以上上下文记忆 |
| F-001-04 | 语音输入 | P1 | 按住说话，语音识别后发送 | 中文识别准确率>95% |
| F-001-05 | 语音播报 | P1 | AI回复支持语音朗读 | 支持语速调节（0.5x-2x） |
| F-001-06 | 会话管理 | P1 | 新建/重命名/删除/搜索历史会话 | 支持关键词搜索历史消息 |
| F-001-07 | 消息编辑 | P2 | 重新编辑已发送消息，AI重新回答 | 支持单条消息重新生成 |
| F-001-08 | 对话分享 | P2 | 生成对话分享链接或图片 | 支持导出为PDF/图片 |

#### 3.1.4 业务流程图

```
用户打开对话页
    │
    ▼
输入消息（文本/语音）
    │
    ├──→ 语音消息 → 语音识别服务 → 文本
    │
    ▼
选择模型 + 模式（快速/深度）
    │
    ▼
发送至后端API
    │
    ├──→ 快速模式：调用轻量级模型（豆包-Lite）
    ├──→ 深度模式：调用推理模型（DeepSeek-R1）
    │
    ▼
流式返回AI回答
    │
    ▼
前端渲染（Markdown/代码高亮/公式）
    │
    ▼
用户反馈（点赞/点踩/复制/分享）
```

#### 3.1.5 界面原型要点

- **输入区**：底部固定输入框，左侧语音按钮，右侧发送按钮，中间文本输入
- **消息区**：用户消息右对齐（白底），AI消息左对齐（深灰底），带模型头像标识
- **工具栏**：每条AI消息下方显示"复制/重新生成/语音播报/分享"按钮
- **模式切换**：输入框上方显示"快速模式 ⚡ / 深度模式 🔍"切换开关

---

### 3.2 AI图片理解与生成模块（F-002）

#### 3.2.1 功能概述

支持用户上传图片进行内容理解（VLM视觉语言模型），以及通过文本描述生成图片（文生图），实现图片相关的全链路AI能力。

#### 3.2.2 用户故事

> **US-004**：作为市场人员，我希望上传设计草图让AI分析并给出优化建议，以便提升设计效率。
>
> **US-005**：作为内容创作者，我希望通过文字描述生成配图，以便快速制作文章封面。
>
> **US-006**：作为教师，我希望上传学生作业图片让AI批改，以便节省批改时间。

#### 3.2.3 功能清单

| 功能ID | 功能名称 | 优先级 | 描述 | 验收标准 |
|--------|----------|--------|------|----------|
| F-002-01 | 图片上传 | P0 | 支持JPG/PNG/GIF/WebP格式上传 | 单张最大10MB，支持拖拽上传 |
| F-002-02 | 图片理解 | P0 | AI分析图片内容并回答相关问题 | 支持多轮图文对话 |
| F-002-03 | OCR识别 | P1 | 提取图片中的文字内容 | 支持中英文混排，准确率>90% |
| F-002-04 | 文生图 | P1 | 根据文本描述生成图片 | 支持风格选择（写实/动漫/油画等） |
| F-002-05 | 图生图 | P2 | 上传参考图+描述生成新图 | 支持风格迁移、局部重绘 |
| F-002-06 | 图片画廊 | P2 | 管理生成的图片历史 | 支持分类、标签、下载、删除 |
| F-002-07 | 智能扩图 | P3 | 扩展图片边缘内容 | 支持1.5x/2x扩展 |

#### 3.2.4 业务流程图（图片理解）

```
用户上传图片
    │
    ▼
图片预处理（压缩/格式转换）
    │
    ▼
上传至对象存储（OSS/COS）
    │
    ▼
调用VLM模型（通义Qwen-VL-Max）
    │
    ▼
返回图片内容描述/回答用户问题
    │
    ▼
前端渲染（图片+文字并排展示）
```

#### 3.2.5 业务流程图（文生图）

```
用户输入图片描述
    │
    ▼
选择风格/尺寸/数量
    │
    ▼
发送生成请求（通义万相/文心一格）
    │
    ▼
异步任务队列（Celery）
    │
    ▼
轮询生成进度
    │
    ▼
生成完成 → 展示结果 → 保存至画廊
```

---

### 3.3 多格式文档上传与解析模块（F-003）

#### 3.3.1 功能概述

支持PDF、Word、Excel、PPT、TXT、图片等多种格式文档的上传、解析、存储与智能问答，基于RAG（检索增强生成）技术实现文档内容的精准问答。

#### 3.3.2 用户故事

> **US-007**：作为法务人员，我希望上传合同PDF让AI审查风险条款，以便快速发现潜在问题。
>
> **US-008**：作为分析师，我希望上传Excel数据表让AI生成分析报告，以便节省数据处理时间。
>
> **US-009**：作为学生，我希望上传论文PDF进行摘要提取和知识点问答，以便提高学习效率。

#### 3.3.3 功能清单

| 功能ID | 功能名称 | 优先级 | 描述 | 验收标准 |
|--------|----------|--------|------|----------|
| F-003-01 | 多格式上传 | P0 | 支持PDF/DOCX/XLSX/PPTX/TXT/图片 | 单文件最大50MB，批量上传10个 |
| F-003-02 | 内容解析 | P0 | 提取文档文本、表格、图片 | 保持原文档结构层级 |
| F-003-03 | 文档向量化 | P0 | 文档切片+Embedding+向量存储 | 切片语义完整，检索准确率>85% |
| F-003-04 | 文档问答 | P0 | 基于文档内容的RAG问答 | 回答引用原文出处 |
| F-003-05 | 摘要生成 | P1 | 自动生成文档摘要、关键词、大纲 | 摘要覆盖率>80% |
| F-003-06 | 对比分析 | P1 | 多文档对比差异、找共同点 | 支持2-5个文档对比 |
| F-003-07 | 格式转换 | P2 | PDF转Word/图片转文字等 | 保留原始排版格式 |
| F-003-08 | 文档库管理 | P2 | 文件夹管理、权限设置、分享 | 支持企业级权限控制 |

#### 3.3.4 技术流程图（RAG Pipeline）

```
文档上传
    │
    ▼
格式识别 → 选择解析器
    │
    ├──→ PDF → PyMuPDF/pdfplumber → 文本+表格+图片
    ├──→ Word → python-docx → 段落+表格+样式
    ├──→ Excel → openpyxl/pandas → 结构化数据
    ├──→ PPT → python-pptx → 幻灯片内容
    └──→ 图片 → PaddleOCR → 文字提取
    │
    ▼
文本清洗（去页眉页脚/去重/标准化）
    │
    ▼
智能切片（LangChain TextSplitter）
    │
    ├──→ 按段落切片（保持语义完整）
    ├──→ 按Token数切片（重叠200token）
    └──→ 表格单独切片（保留表头）
    │
    ▼
向量化（Embedding模型）
    │
    ▼
存储至向量数据库（Milvus/pgvector）
    │
    ▼
用户提问 → 向量化 → 相似度检索Top5 → 拼接上下文 → LLM生成回答
```

---

### 3.4 联网搜索功能模块（F-004）

#### 3.4.1 功能概述

在AI对话中集成实时网络搜索能力，确保回答包含最新信息，支持搜索结果溯源、多源整合、垂直搜索等高级功能。

#### 3.4.2 用户故事

> **US-010**：作为投资者，我希望询问最新股市行情，AI能实时搜索并分析，以便做出投资决策。
>
> **US-011**：作为记者，我希望核实某个新闻事件的真实性，AI能搜索多个来源交叉验证。

#### 3.4.3 功能清单

| 功能ID | 功能名称 | 优先级 | 描述 | 验收标准 |
|--------|----------|--------|------|----------|
| F-004-01 | 实时搜索 | P0 | 对话中触发网络搜索获取最新信息 | 搜索结果时效性<24小时 |
| F-004-02 | 信源标注 | P0 | 每条信息标注来源链接 | 支持点击跳转原文 |
| F-004-03 | 搜索模式 | P1 | 快速搜索（摘要）/深度搜索（详细） | 深度搜索至少检索10个来源 |
| F-004-04 | 垂直搜索 | P1 | 限定搜索范围（新闻/学术/百科/站内） | 支持筛选条件 |
| F-004-05 | 搜索历史 | P2 | 保存搜索记录，支持重新搜索 | 支持导出搜索报告 |
| F-004-06 | 智能摘要 | P2 | 多搜索结果自动去重整合 | 去重准确率>90% |

#### 3.4.4 业务流程图

```
用户提问（开启搜索开关）
    │
    ▼
意图识别 → 判断是否需要搜索
    │
    ▼
生成搜索关键词（LLM优化）
    │
    ▼
并行调用多个搜索引擎API
    │
    ├──→ 百度搜索API
    ├──→ 必应搜索API
    └──→ 360搜索API
    │
    ▼
结果聚合（去重/排序/评分）
    │
    ▼
网页内容抓取（Playwright/Scrapy）
    │
    ▼
正文提取（trafilatura/BeautifulSoup）
    │
    ▼
内容清洗（去广告/去导航/标准化）
    │
    ▼
拼接上下文 → 调用LLM生成回答
    │
    ▼
回答渲染（带信源标注卡片）
```

---

### 3.5 快速模式与深度模式切换（F-005）

#### 3.5.1 功能概述

提供两种对话模式切换，满足不同场景下的响应速度与推理深度需求。快速模式追求即时响应，深度模式追求高质量推理。

#### 3.5.2 用户故事

> **US-012**：作为客服人员，我希望快速获得标准答案回复客户，以便提高响应速度。
>
> **US-013**：作为研究员，我希望AI进行深度推理和批判性思考，以便获得高质量分析。

#### 3.5.3 功能清单

| 功能ID | 功能名称 | 优先级 | 描述 | 验收标准 |
|--------|----------|--------|------|----------|
| F-005-01 | 模式切换 | P0 | 一键切换快速/深度模式 | 切换即时生效，无需刷新 |
| F-005-02 | 快速模式 | P0 | 调用轻量级模型，首字延迟<0.5秒 | 适合简单问答、闲聊 |
| F-005-03 | 深度模式 | P0 | 调用推理模型，展示思维链 | 支持分步推理、自我验证 |
| F-005-04 | 智能推荐 | P1 | 根据问题复杂度自动推荐模式 | 准确率>80% |
| F-005-05 | 模式记忆 | P1 | 记住用户偏好模式 | 按会话/全局记忆 |
| F-005-06 | 思维链展示 | P2 | 深度模式下展示AI推理过程 | 可折叠/展开 |

#### 3.5.4 模式对比表

| 维度 | 快速模式 ⚡ | 深度模式 🔍 |
|------|------------|------------|
| **目标模型** | 豆包-Lite / 通义-Turbo | DeepSeek-R1 / 通义-Max |
| **首字延迟** | <0.5秒 | 2-5秒 |
| **生成速度** | 120 Token/s | 40 Token/s |
| **推理能力** | 基础问答 | 复杂推理、数学、代码 |
| **思维链** | 不展示 | 展示详细推理过程 |
| **适用场景** | 日常问答、闲聊、简单查询 | 代码编写、数学计算、深度分析 |
| **Token成本** | 低（约1-2元/百万token） | 中（约4-8元/百万token） |
| **上下文长度** | 8K-32K | 64K-200K |

---

### 3.6 多模型API本地管理模块（F-006）

#### 3.6.1 功能概述

提供统一的后台管理界面，支持添加、配置、监控多个大模型API，实现模型路由、用量统计、成本控制和故障自动切换。

#### 3.6.2 用户故事

> **US-014**：作为系统管理员，我希望统一管理所有AI模型的API Key，以便安全轮换和权限控制。
>
> **US-015**：作为财务负责人，我希望查看各模型的用量和费用统计，以便控制成本。
>
> **US-016**：作为技术负责人，我希望在模型故障时自动切换到备用模型，以便保证服务稳定性。

#### 3.6.3 功能清单

| 功能ID | 功能名称 | 优先级 | 描述 | 验收标准 |
|--------|----------|--------|------|----------|
| F-006-01 | 模型配置 | P0 | 添加/编辑/删除模型配置 | 支持OpenAI兼容格式 |
| F-006-02 | API Key管理 | P0 | 加密存储、权限分级、定期轮换 | AES-256加密，支持批量导入 |
| F-006-03 | 模型路由 | P0 | 按功能/负载/成本智能路由 | 支持权重配置 |
| F-006-04 | 用量统计 | P0 | 按用户/模型/时间维度统计Token | 实时更新，支持导出CSV |
| F-006-05 | 成本预警 | P1 | 设置用量阈值，超额告警 | 支持邮件/短信/ webhook |
| F-006-06 | 健康监控 | P1 | 模型可用性检测，故障自动切换 | 检测间隔30秒，切换时间<5秒 |
| F-006-07 | 优先级配置 | P2 | 设置模型优先级与fallback策略 | 支持多级fallback |
| F-006-08 | 模型对比 | P2 | 同一问题多模型并行对比 | 支持3-5个模型同时对比 |

#### 3.6.4 模型配置表结构

| 字段 | 类型 | 说明 | 示例 |
|------|------|------|------|
| id | INT | 主键 | 1 |
| name | VARCHAR | 模型显示名称 | DeepSeek-V3 |
| provider | VARCHAR | 提供商 | deepseek |
| model_code | VARCHAR | 模型代码 | deepseek-chat |
| base_url | VARCHAR | API基础地址 | https://api.deepseek.com |
| api_key | VARCHAR(encrypted) | 加密存储的Key | sk-**** |
| max_tokens | INT | 最大输出长度 | 8192 |
| temperature | FLOAT | 温度参数 | 0.7 |
| priority | INT | 优先级（1-10） | 5 |
| is_active | BOOLEAN | 是否启用 | true |
| cost_per_1k_input | DECIMAL | 输入单价（元） | 0.002 |
| cost_per_1k_output | DECIMAL | 输出单价（元） | 0.008 |
| supported_modes | JSON | 支持的模式 | ["fast", "deep"] |
| supported_features | JSON | 支持的功能 | ["chat", "image_understand"] |

---

## 4. 技术架构设计

### 4.1 总体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                        客户端层                               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │  Web端      │  │  移动端H5   │  │  微信小程序         │ │
│  │  Vue3 SPA   │  │  响应式适配 │  │  轻量版             │ │
│  └─────────────┘  └─────────────┘  └─────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │ HTTPS/WSS
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      网关与负载均衡层                        │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  Nginx (SSL终止 + 反向代理 + 静态资源分发)              │ │
│  └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                       应用服务层                             │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  FastAPI 异步服务 (Python 3.11+)                        │ │
│  │  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐        │ │
│  │  │ Chat    │ │ Doc     │ │ Image   │ │ Search  │        │ │
│  │  │ Service │ │ Service │ │ Service │ │ Service │        │ │
│  │  └─────────┘ └─────────┘ └─────────┘ └─────────┘        │ │
│  │  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐        │ │
│  │  │ Voice   │ │ Model   │ │ User    │ │ Admin   │        │ │
│  │  │ Service │ │ Service │ │ Service │ │ Service │        │ │
│  │  └─────────┘ └─────────┘ └─────────┘ └─────────┘        │ │
│  └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   数据存储层  │    │   缓存与消息  │    │   外部服务层  │
│  ┌────────┐  │    │  ┌────────┐  │    │  ┌────────┐  │
│  │ MySQL  │  │    │  │ Redis  │  │    │  │ 各模型  │  │
│  │ 8.0    │  │    │  │ 7.0    │  │    │  │ API    │  │
│  │ 主从   │  │    │  │ 集群   │  │    │  │ 网关   │  │
│  └────────┘  │    │  └────────┘  │    │  └────────┘  │
│  ┌────────┐  │    │  ┌────────┐  │    │  ┌────────┐  │
│  │ Milvus │  │    │  │ Celery │  │    │  │ 搜索   │  │
│  │ 向量库 │  │    │  │ 任务   │  │    │  │ API    │  │
│  └────────┘  │    │  │ 队列   │  │    │  └────────┘  │
│  ┌────────┐  │    │  └────────┘  │    │  ┌────────┐  │
│  │ OSS/   │  │    │              │    │  │ 语音   │  │
│  │ COS    │  │    │              │    │  │ API    │  │
│  └────────┘  │    │              │    │  └────────┘  │
└──────────────┘    └──────────────┘    └──────────────┘
```

### 4.2 技术栈详细清单

#### 4.2.1 前端技术栈

| 技术 | 版本 | 用途 | 选型理由 |
|------|------|------|----------|
| Vue 3 | 3.4+ | 前端框架 | Composition API，性能优异，生态成熟 |
| Element Plus | 2.7+ | UI组件库 | 企业级组件丰富，支持深色主题定制 |
| Pinia | 2.1+ | 状态管理 | Vue官方推荐，TypeScript支持好 |
| Vue Router | 4.2+ | 路由管理 | 与Vue3深度集成，支持动态路由 |
| Axios | 1.6+ | HTTP客户端 | 拦截器机制完善，支持SSE |
| Markdown-it | 14+ | Markdown渲染 | 插件丰富，支持数学公式 |
| Highlight.js | 11+ | 代码高亮 | 支持500+语言，主题丰富 |
| KaTeX | 0.16+ | LaTeX公式渲染 | 性能优于MathJax，支持SSR |
| ECharts | 5.4+ | 数据可视化 | 图表类型丰富，中文文档完善 |
| Recorder.js | 自定义 | 语音录制 | 纯JS实现，兼容性好 |
| Vite | 5.0+ | 构建工具 | 极速HMR，Rollup打包 |
| TypeScript | 5.3+ | 类型系统 | 大型项目必备，IDE支持好 |

#### 4.2.2 后端技术栈

| 技术 | 版本 | 用途 | 选型理由 |
|------|------|------|----------|
| FastAPI | 0.115+ | Web框架 | 异步原生，自动生成文档，性能接近Go |
| Python | 3.11+ | 编程语言 | 异步IO优化，类型提示完善 |
| SQLAlchemy | 2.0+ | ORM框架 | 异步支持，强大的查询构建器 |
| asyncmy | 0.2+ | MySQL异步驱动 | 纯Python异步MySQL连接 |
| Pydantic | 2.5+ | 数据校验 | v2性能提升10倍，与FastAPI无缝集成 |
| Celery | 5.3+ | 异步任务队列 | 分布式任务处理，支持定时任务 |
| Redis | 7.0+ | 缓存/消息队列 | 高性能KV存储，支持Stream |
| PyJWT | 2.8+ | JWT认证 | 标准JWT实现，支持多种算法 |
| Passlib | 1.7+ | 密码哈希 | 支持bcrypt/argon2等现代算法 |
| python-multipart | 0.0.6+ | 文件上传 | FastAPI文件上传依赖 |
| Pillow | 10+ | 图片处理 | Python图像处理标准库 |
| PyMuPDF | 1.23+ | PDF解析 | 文本/表格/图片提取能力强 |
| python-docx | 1.1+ | Word解析 | 段落、表格、样式完整提取 |
| openpyxl | 3.1+ | Excel解析 | 支持xlsx读写，与pandas集成 |
| python-pptx | 0.6+ | PPT解析 | 幻灯片内容提取 |
| PaddleOCR | 2.7+ | OCR识别 | 中文识别准确率业界领先 |
| LangChain | 0.1+ | LLM应用框架 | RAG、Agent、Memory完整支持 |
| Milvus | 2.3+ | 向量数据库 | 十亿级向量检索，GPU加速 |
| Prometheus | 2.45+ | 监控采集 | 云原生监控标准 |
| Grafana | 10+ | 监控可视化 | 丰富的仪表盘模板 |

#### 4.2.3 部署与运维

| 技术 | 版本 | 用途 |
|------|------|------|
| Docker | 24+ | 容器化打包 |
| Docker Compose | 2.20+ | 本地/测试环境编排 |
| Kubernetes | 1.28+ | 生产环境编排（可选） |
| Nginx | 1.24+ | 反向代理、SSL、静态资源 |
| GitHub Actions | — | CI/CD流水线 |
| Sentry | — | 错误追踪与性能监控 |

### 4.3 接口规范

#### 4.3.1 RESTful API 规范

- **基础路径**：`/api/v1`
- **认证方式**：`Authorization: Bearer <JWT>`
- **响应格式**：统一JSON格式

```json
{
  "code": 200,
  "message": "success",
  "data": {},
  "timestamp": 1720886400
}
```

- **错误码规范**：

| 错误码 | 含义 | 说明 |
|--------|------|------|
| 200 | 成功 | 请求处理成功 |
| 400 | 请求参数错误 | 参数校验失败 |
| 401 | 未授权 | Token无效或过期 |
| 403 | 禁止访问 | 权限不足 |
| 404 | 资源不存在 | 请求的资源未找到 |
| 429 | 请求过于频繁 | 触发限流 |
| 500 | 服务器内部错误 | 服务端异常 |
| 503 | 服务不可用 | 模型服务故障 |

#### 4.3.2 SSE 流式接口规范

```
GET /api/v1/chat/stream
Content-Type: text/event-stream

事件格式：
data: {"chunk": "你好", "finish_reason": null}


data: {"chunk": "！", "finish_reason": null}


data: {"chunk": "", "finish_reason": "stop", "usage": {"prompt_tokens": 10, "completion_tokens": 20}}


```

---

## 5. 数据模型设计

### 5.1 实体关系图（ER Diagram）

```
┌─────────────┐       ┌─────────────┐       ┌─────────────┐
│   users     │       │conversations│       │   messages  │
├─────────────┤       ├─────────────┤       ├─────────────┤
│ id (PK)     │◄──────┤ id (PK)     │◄──────┤ id (PK)     │
│ username    │   1:N │ user_id(FK) │   1:N │ conv_id(FK) │
│ email       │       │ title       │       │ role        │
│ password    │       │ model_id    │       │ content     │
│ avatar      │       │ mode        │       │ msg_type    │
│ status      │       │ status      │       │ tokens_used │
│ created_at  │       │ created_at  │       │ created_at  │
└─────────────┘       └─────────────┘       └─────────────┘
       │
       │ 1:N
       ▼
┌─────────────┐       ┌─────────────┐       ┌─────────────┐
│  documents  │       │voice_records│       │  ai_models  │
├─────────────┤       ├─────────────┤       ├─────────────┤
│ id (PK)     │       │ id (PK)     │       │ id (PK)     │
│ user_id(FK) │       │ user_id(FK) │       │ name        │
│ filename    │       │ audio_path  │       │ provider    │
│ file_path   │       │ duration    │       │ model_code  │
│ file_type   │       │ transcript  │       │ base_url    │
│ parsed_cont │       │ created_at  │       │ api_key     │
│ status      │       └─────────────┘       │ config      │
│ created_at  │                               │ is_active   │
└─────────────┘                               │ priority    │
                                              │ created_at  │
                                              └─────────────┘
                                                     ▲
                                                     │ 1:N
                                              ┌─────────────┐
                                              │usage_records│
                                              ├─────────────┤
                                              │ id (PK)     │
                                              │ model_id(FK)│
                                              │ user_id(FK) │
                                              │ prompt_tokens│
                                              │ completion_t│
                                              │ cost        │
                                              │ created_at  │
                                              └─────────────┘
```

### 5.2 核心表结构定义

#### 5.2.1 用户表（users）

```sql
CREATE TABLE users (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    username        VARCHAR(50) NOT NULL COMMENT '用户名',
    email           VARCHAR(100) NOT NULL COMMENT '邮箱',
    password_hash   VARCHAR(255) NOT NULL COMMENT '密码哈希',
    avatar          VARCHAR(255) DEFAULT NULL COMMENT '头像URL',
    phone           VARCHAR(20) DEFAULT NULL COMMENT '手机号',
    status          TINYINT DEFAULT 1 COMMENT '状态：0-禁用，1-正常',
    role            ENUM('user', 'admin', 'superadmin') DEFAULT 'user' COMMENT '角色',
    quota_daily     INT DEFAULT 100000 COMMENT '每日Token配额',
    quota_used      INT DEFAULT 0 COMMENT '已使用Token数',
    last_login_at   DATETIME DEFAULT NULL,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE KEY uk_email (email),
    UNIQUE KEY uk_username (username),
    KEY idx_status (status),
    KEY idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';
```

#### 5.2.2 会话表（conversations）

```sql
CREATE TABLE conversations (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id         BIGINT UNSIGNED NOT NULL COMMENT '用户ID',
    title           VARCHAR(200) DEFAULT '新对话' COMMENT '会话标题',
    model_id        BIGINT UNSIGNED NOT NULL COMMENT '使用模型ID',
    mode            ENUM('fast', 'deep') DEFAULT 'fast' COMMENT '对话模式',
    is_search_enabled TINYINT DEFAULT 0 COMMENT '是否开启联网搜索',
    status          TINYINT DEFAULT 1 COMMENT '状态：0-删除，1-正常',
    total_tokens    INT DEFAULT 0 COMMENT '会话总Token数',
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (model_id) REFERENCES ai_models(id),
    KEY idx_user_id (user_id),
    KEY idx_updated_at (updated_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='会话表';
```

#### 5.2.3 消息表（messages）

```sql
CREATE TABLE messages (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    conversation_id BIGINT UNSIGNED NOT NULL COMMENT '会话ID',
    role            ENUM('user', 'assistant', 'system') NOT NULL COMMENT '消息角色',
    content         LONGTEXT NOT NULL COMMENT '消息内容',
    content_type    ENUM('text', 'image', 'voice', 'file', 'mixed') DEFAULT 'text' COMMENT '内容类型',
    extra_data      JSON DEFAULT NULL COMMENT '额外数据（图片URL、文件ID等）',
    tokens_used     INT DEFAULT 0 COMMENT '消耗Token数',
    latency_ms      INT DEFAULT NULL COMMENT '响应延迟（毫秒）',
    model_id        BIGINT UNSIGNED DEFAULT NULL COMMENT '实际使用的模型ID',
    parent_id       BIGINT UNSIGNED DEFAULT NULL COMMENT '父消息ID（用于重新生成）',
    status          TINYINT DEFAULT 1 COMMENT '状态：0-删除，1-正常',
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
    FOREIGN KEY (model_id) REFERENCES ai_models(id),
    KEY idx_conversation_id (conversation_id),
    KEY idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='消息表';
```

#### 5.2.4 AI模型表（ai_models）

```sql
CREATE TABLE ai_models (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(100) NOT NULL COMMENT '模型显示名称',
    provider        VARCHAR(50) NOT NULL COMMENT '提供商',
    model_code      VARCHAR(100) NOT NULL COMMENT '模型代码',
    base_url        VARCHAR(255) NOT NULL COMMENT 'API基础地址',
    api_key         VARCHAR(255) NOT NULL COMMENT 'API密钥（加密存储）',
    max_tokens      INT DEFAULT 4096 COMMENT '最大输出长度',
    temperature     DECIMAL(3,2) DEFAULT 0.70 COMMENT '温度参数',
    top_p           DECIMAL(3,2) DEFAULT 0.90 COMMENT 'Top P',
    priority        INT DEFAULT 5 COMMENT '优先级（1-10）',
    is_active       TINYINT DEFAULT 1 COMMENT '是否启用',
    supports_chat   TINYINT DEFAULT 1 COMMENT '是否支持对话',
    supports_image_understand TINYINT DEFAULT 0 COMMENT '是否支持图片理解',
    supports_image_generate TINYINT DEFAULT 0 COMMENT '是否支持图片生成',
    supports_document TINYINT DEFAULT 0 COMMENT '是否支持文档处理',
    supports_voice  TINYINT DEFAULT 0 COMMENT '是否支持语音',
    cost_per_1k_input DECIMAL(10,6) DEFAULT 0.000000 COMMENT '输入单价（元/千token）',
    cost_per_1k_output DECIMAL(10,6) DEFAULT 0.000000 COMMENT '输出单价（元/千token）',
    config          JSON DEFAULT NULL COMMENT '额外配置参数',
    description     TEXT DEFAULT NULL COMMENT '模型描述',
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE KEY uk_provider_model (provider, model_code),
    KEY idx_is_active (is_active),
    KEY idx_priority (priority)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI模型配置表';
```

#### 5.2.5 文档表（documents）

```sql
CREATE TABLE documents (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id         BIGINT UNSIGNED NOT NULL COMMENT '用户ID',
    folder_id       BIGINT UNSIGNED DEFAULT NULL COMMENT '文件夹ID',
    filename        VARCHAR(255) NOT NULL COMMENT '原始文件名',
    file_path       VARCHAR(500) NOT NULL COMMENT '存储路径',
    file_type       VARCHAR(50) NOT NULL COMMENT '文件类型（pdf/docx/xlsx等）',
    file_size       BIGINT UNSIGNED NOT NULL COMMENT '文件大小（字节）',
    parsed_content  LONGTEXT DEFAULT NULL COMMENT '解析后的文本内容',
    parsed_status   ENUM('pending', 'processing', 'completed', 'failed') DEFAULT 'pending' COMMENT '解析状态',
    parsed_at       DATETIME DEFAULT NULL COMMENT '解析完成时间',
    chunk_count     INT DEFAULT 0 COMMENT '切片数量',
    vector_status   ENUM('pending', 'processing', 'completed', 'failed') DEFAULT 'pending' COMMENT '向量化状态',
    is_public       TINYINT DEFAULT 0 COMMENT '是否公开',
    tags            JSON DEFAULT NULL COMMENT '标签',
    status          TINYINT DEFAULT 1 COMMENT '状态：0-删除，1-正常',
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    KEY idx_user_id (user_id),
    KEY idx_file_type (file_type),
    KEY idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='文档表';
```

#### 5.2.6 用量记录表（usage_records）

```sql
CREATE TABLE usage_records (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id         BIGINT UNSIGNED NOT NULL COMMENT '用户ID',
    model_id        BIGINT UNSIGNED NOT NULL COMMENT '模型ID',
    conversation_id BIGINT UNSIGNED DEFAULT NULL COMMENT '会话ID',
    feature_type    ENUM('chat', 'image_understand', 'image_generate', 'document', 'search', 'voice') NOT NULL COMMENT '功能类型',
    prompt_tokens   INT DEFAULT 0 COMMENT '输入Token数',
    completion_tokens INT DEFAULT 0 COMMENT '输出Token数',
    total_tokens    INT DEFAULT 0 COMMENT '总Token数',
    cost_cny        DECIMAL(10,6) DEFAULT 0.000000 COMMENT '费用（人民币）',
    latency_ms      INT DEFAULT NULL COMMENT '响应延迟',
    status          ENUM('success', 'failed', 'cached') DEFAULT 'success' COMMENT '状态',
    error_message   VARCHAR(500) DEFAULT NULL COMMENT '错误信息',
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (model_id) REFERENCES ai_models(id),
    KEY idx_user_id (user_id),
    KEY idx_model_id (model_id),
    KEY idx_created_at (created_at),
    KEY idx_feature_type (feature_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用量记录表';
```

---

## 6. UI/UX设计规范

### 6.1 设计原则

1. **极简主义**：减少视觉噪音，突出内容本身
2. **深色优先**：默认深色主题，保护长时间办公用户视力
3. **即时反馈**：所有操作都有明确的加载状态和结果提示
4. **一致性**：全局统一的交互模式、色彩、字体、间距
5. **无障碍**：支持键盘导航、屏幕阅读器、高对比度模式

### 6.2 色彩系统

#### 6.2.1 主色调

| 名称 | 色值 | 用途 |
|------|------|------|
| 品牌主色 | `#6366F1` | 按钮、链接、强调元素 |
| 品牌辅色 | `#8B5CF6` | 渐变、hover状态、标签 |
| 品牌渐变 | `linear-gradient(135deg, #6366F1, #8B5CF6)` | 主要按钮、头部装饰 |

#### 6.2.2 背景色（深色主题）

| 名称 | 色值 | 用途 |
|------|------|------|
| 页面背景 | `#0F0F1A` | 整个页面底色 |
| 卡片背景 | `#1A1A2E` | 卡片、面板、输入框背景 |
| 悬浮背景 | `#252542` | hover状态、下拉菜单 |
| 边框色 | `#2D2D44` | 分割线、边框 |
| 选中背景 | `#3E3E5E` | 选中状态、当前会话 |

#### 6.2.3 文字色（深色主题）

| 名称 | 色值 | 用途 |
|------|------|------|
| 主文字 | `#E8E8ED` | 标题、正文 |
| 次文字 | `#A0A0B8` | 描述、辅助信息 |
| 禁用文字 | `#6B6B80` | 禁用状态、占位符 |
| 链接文字 | `#818CF8` | 可点击链接 |
| 错误文字 | `#EF4444` | 错误提示 |
| 成功文字 | `#22C55E` | 成功提示 |

#### 6.2.4 功能色

| 名称 | 色值 | 用途 |
|------|------|------|
| 快速模式 | `#F59E0B` | 快速模式标识 |
| 深度模式 | `#3B82F6` | 深度模式标识 |
| 语音按钮 | `#EF4444` | 录音中状态 |
| 搜索按钮 | `#10B981` | 联网搜索开启 |

### 6.3 字体规范

| 层级 | 字体 | 字号 | 字重 | 行高 | 用途 |
|------|------|------|------|------|------|
| 大标题 | Inter / 系统字体 | 24px | 600 | 1.3 | 页面标题 |
| 小标题 | Inter / 系统字体 | 18px | 600 | 1.4 | 卡片标题 |
| 正文 | Inter / 系统字体 | 14px | 400 | 1.6 | 对话内容 |
| 辅助文字 | Inter / 系统字体 | 12px | 400 | 1.5 | 时间戳、标签 |
| 代码 | JetBrains Mono / Fira Code | 13px | 400 | 1.6 | 代码块 |

### 6.4 间距系统

| Token | 值 | 用途 |
|-------|-----|------|
| space-1 | 4px | 图标内边距、紧凑间距 |
| space-2 | 8px | 按钮内边距、小间距 |
| space-3 | 12px | 输入框内边距 |
| space-4 | 16px | 卡片内边距、标准间距 |
| space-5 | 20px | 大间距 |
| space-6 | 24px | 区块间距 |
| space-8 | 32px | 大区块间距 |
| space-10 | 40px | 页面边距 |

### 6.5 组件规范

#### 6.5.1 对话消息气泡

**用户消息（右侧）**
- 背景色：`#6366F1`
- 文字色：`#FFFFFF`
- 圆角：`12px 12px 4px 12px`
- 最大宽度：70%
- 内边距：`12px 16px`
- 阴影：`0 2px 8px rgba(99, 102, 241, 0.2)`

**AI消息（左侧）**
- 背景色：`#1A1A2E`
- 文字色：`#E8E8ED`
- 圆角：`12px 12px 12px 4px`
- 最大宽度：85%
- 内边距：`16px`
- 边框：`1px solid #2D2D44`
- 阴影：`0 1px 4px rgba(0, 0, 0, 0.1)`

#### 6.5.2 输入框

- 背景色：`#1A1A2E`
- 边框：`1px solid #2D2D44`
- 圆角：`16px`
- 内边距：`16px 56px 16px 16px`（右侧留出发送按钮空间）
- 聚焦边框：`1px solid #6366F1`
- 聚焦阴影：`0 0 0 3px rgba(99, 102, 241, 0.15)`
- 占位符颜色：`#6B6B80`
- 最大高度：`200px`（自动扩展）

#### 6.5.3 模式切换按钮

**快速模式 ⚡**
- 背景：`rgba(245, 158, 11, 0.1)`
- 边框：`1px solid rgba(245, 158, 11, 0.3)`
- 文字：`#F59E0B`
- 激活状态：背景变为 `#F59E0B`，文字变为 `#FFFFFF`

**深度模式 🔍**
- 背景：`rgba(59, 130, 246, 0.1)`
- 边框：`1px solid rgba(59, 130, 246, 0.3)`
- 文字：`#3B82F6`
- 激活状态：背景变为 `#3B82F6`，文字变为 `#FFFFFF`

### 6.6 页面布局

#### 6.6.1 主界面布局（三栏式）

```
┌─────────────────────────────────────────────────────────────┐
│  Header (56px)                                               │
│  [Logo]  [快速/深度切换]  [搜索开关]  [模型选择]  [用户头像]   │
├──────────┬──────────────────────────────────┬───────────────┤
│          │                                  │               │
│  Sidebar │        Main Chat Area            │   Right Panel │
│  (260px) │        (flexible)                │   (300px)     │
│          │                                  │  (collapsible)│
│  [新建]  │                                  │               │
│  会话列表 │      用户消息                    │  [文档面板]   │
│  - 会话1 │      AI消息                      │  [图片面板]   │
│  - 会话2 │      用户消息                    │  [设置面板]   │
│  - 会话3 │      AI消息                      │               │
│          │                                  │               │
│          │      ┌─────────────────────┐     │               │
│          │      │   Input Area        │     │               │
│          │      │  [语音][输入框][发] │     │               │
│          │      └─────────────────────┘     │               │
│          │                                  │               │
└──────────┴──────────────────────────────────┴───────────────┘
```

#### 6.6.2 响应式断点

| 断点 | 宽度 | 布局调整 |
|------|------|----------|
| Desktop XL | ≥1440px | 三栏完整显示 |
| Desktop | 1280-1439px | 右侧面板可折叠 |
| Tablet | 768-1279px | 隐藏右侧面板，Sidebar可折叠 |
| Mobile | <768px | 单栏布局，底部导航 |

### 6.7 交互动效

| 场景 | 动画 | 时长 | 缓动函数 |
|------|------|------|----------|
| 消息发送 | 从底部滑入 + 淡入 | 300ms | ease-out |
| AI消息流式 | 逐字淡入 | 50ms/字 | linear |
| 模式切换 | 背景色渐变 | 200ms | ease-in-out |
| 侧边栏展开 | 宽度展开 + 内容淡入 | 250ms | cubic-bezier(0.4, 0, 0.2, 1) |
| 加载状态 | 骨架屏闪烁 | 1.5s循环 | ease-in-out |
| 弹窗出现 | 缩放 + 淡入 | 200ms | ease-out |
| 按钮Hover | 背景色变亮 + 上移1px | 150ms | ease-out |

---

## 7. API接口设计

### 7.1 认证模块

#### 7.1.1 用户注册
```
POST /api/v1/auth/register
Content-Type: application/json

Request:
{
  "username": "string",      // 必填，3-50字符
  "email": "string",         // 必填，有效邮箱格式
  "password": "string",      // 必填，8-32字符，含大小写+数字
  "phone": "string"          // 可选，手机号
}

Response:
{
  "code": 200,
  "message": "注册成功",
  "data": {
    "user_id": 1,
    "username": "xxx",
    "email": "xxx@example.com",
    "token": "eyJhbGciOiJIUzI1NiIs...",
    "expires_at": "2026-07-14T21:38:00Z"
  }
}
```

#### 7.1.2 用户登录
```
POST /api/v1/auth/login
Content-Type: application/json

Request:
{
  "email": "string",
  "password": "string"
}

Response:
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "bearer",
    "expires_in": 3600,
    "user": {
      "id": 1,
      "username": "xxx",
      "email": "xxx@example.com",
      "avatar": "https://...",
      "role": "user"
    }
  }
}
```

#### 7.1.3 Token刷新
```
POST /api/v1/auth/refresh
Authorization: Bearer <refresh_token>

Response:
{
  "code": 200,
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "expires_in": 3600
  }
}
```

### 7.2 对话模块

#### 7.2.1 创建会话
```
POST /api/v1/conversations
Authorization: Bearer <token>
Content-Type: application/json

Request:
{
  "title": "string",           // 可选，默认"新对话"
  "model_id": 1,               // 可选，默认系统配置
  "mode": "fast",              // 可选，fast|deep，默认fast
  "is_search_enabled": false   // 可选，默认false
}

Response:
{
  "code": 200,
  "data": {
    "id": 1,
    "title": "新对话",
    "model_id": 1,
    "mode": "fast",
    "is_search_enabled": false,
    "created_at": "2026-07-13T21:38:00Z"
  }
}
```

#### 7.2.2 发送消息（流式）
```
POST /api/v1/conversations/{conversation_id}/messages/stream
Authorization: Bearer <token>
Content-Type: application/json
Accept: text/event-stream

Request:
{
  "content": "string",           // 必填，消息内容
  "content_type": "text",      // 可选，text|image|voice|file|mixed
  "extra_data": {              // 可选，多媒体数据
    "images": ["https://..."],
    "files": [1, 2, 3],
    "voice_url": "https://..."
  },
  "regenerate": false,         // 可选，是否重新生成上一条
  "parent_id": null            // 可选，父消息ID（用于分支对话）
}

Response (SSE):
event: message
data: {"chunk": "你好", "finish_reason": null, "message_id": 100}

event: message
data: {"chunk": "！", "finish_reason": null, "message_id": 100}

event: message
data: {"chunk": "", "finish_reason": "stop", "message_id": 100, "usage": {"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30}}

event: done
data: {"message_id": 100, "conversation_id": 1}
```

#### 7.2.3 获取会话历史
```
GET /api/v1/conversations/{conversation_id}/messages?page=1&page_size=20
Authorization: Bearer <token>

Response:
{
  "code": 200,
  "data": {
    "total": 100,
    "page": 1,
    "page_size": 20,
    "items": [
      {
        "id": 1,
        "role": "user",
        "content": "你好",
        "content_type": "text",
        "created_at": "2026-07-13T21:00:00Z"
      },
      {
        "id": 2,
        "role": "assistant",
        "content": "你好！有什么我可以帮助你的吗？",
        "content_type": "text",
        "tokens_used": 25,
        "model_id": 1,
        "created_at": "2026-07-13T21:00:05Z"
      }
    ]
  }
}
```

#### 7.2.4 获取会话列表
```
GET /api/v1/conversations?page=1&page_size=20&keyword=&sort_by=updated_at
Authorization: Bearer <token>

Response:
{
  "code": 200,
  "data": {
    "total": 50,
    "items": [
      {
        "id": 1,
        "title": "Python学习讨论",
        "model_id": 1,
        "model_name": "DeepSeek-V3",
        "mode": "fast",
        "message_count": 20,
        "last_message": "总结一下今天的内容",
        "updated_at": "2026-07-13T21:38:00Z"
      }
    ]
  }
}
```

#### 7.2.5 语音转文字
```
POST /api/v1/voice/transcribe
Authorization: Bearer <token>
Content-Type: multipart/form-data

Request:
- file: <音频文件> (mp3/wav/m4a, max 10MB, max 60秒)
- language: "zh" (可选，默认自动识别)

Response:
{
  "code": 200,
  "data": {
    "text": "今天的会议主要讨论了三个问题",
    "duration": 15.5,
    "confidence": 0.95
  }
}
```

#### 7.2.6 文字转语音
```
POST /api/v1/voice/synthesize
Authorization: Bearer <token>
Content-Type: application/json

Request:
{
  "text": "string",           // 必填，待合成文本
  "voice_id": "xiaoyan",     // 可选，音色ID
  "speed": 1.0,              // 可选，语速0.5-2.0
  "format": "mp3"            // 可选，mp3/wav
}

Response:
{
  "code": 200,
  "data": {
    "audio_url": "https://oss.example.com/voice/xxx.mp3",
    "duration": 12.3,
    "format": "mp3"
  }
}
```

### 7.3 文档模块

#### 7.3.1 上传文档
```
POST /api/v1/documents
Authorization: Bearer <token>
Content-Type: multipart/form-data

Request:
- files: <文件数组> (支持pdf/docx/xlsx/pptx/txt, max 50MB each, max 10 files)
- folder_id: 1 (可选)
- tags: ["工作", "合同"] (可选，JSON字符串)

Response:
{
  "code": 200,
  "data": {
    "uploaded": [
      {
        "id": 1,
        "filename": "合同.pdf",
        "file_type": "pdf",
        "file_size": 2048000,
        "status": "pending",
        "created_at": "2026-07-13T21:38:00Z"
      }
    ],
    "failed": []
  }
}
```

#### 7.3.2 获取文档列表
```
GET /api/v1/documents?page=1&page_size=20&folder_id=&keyword=&file_type=
Authorization: Bearer <token>

Response:
{
  "code": 200,
  "data": {
    "total": 50,
    "items": [
      {
        "id": 1,
        "filename": "合同.pdf",
        "file_type": "pdf",
        "file_size": 2048000,
        "parsed_status": "completed",
        "chunk_count": 45,
        "tags": ["工作", "合同"],
        "created_at": "2026-07-13T21:38:00Z"
      }
    ]
  }
}
```

#### 7.3.3 文档问答
```
POST /api/v1/documents/{document_id}/chat
Authorization: Bearer <token>
Content-Type: application/json
Accept: text/event-stream

Request:
{
  "question": "string",        // 必填，问题
  "conversation_id": 1,      // 可选，关联会话
  "search_top_k": 5          // 可选，检索片段数，默认5
}

Response (SSE):
event: source
data: {"sources": [{"chunk_id": 1, "content": "...", "page": 5, "score": 0.95}]}

event: message
data: {"chunk": "根据文档内容", "finish_reason": null}

event: message
data: {"chunk": "", "finish_reason": "stop", "usage": {...}}
```

#### 7.3.4 生成文档摘要
```
POST /api/v1/documents/{document_id}/summarize
Authorization: Bearer <token>
Content-Type: application/json

Request:
{
  "max_length": 500,         // 可选，摘要最大长度
  "style": "detailed"        // 可选，brief|detailed|bullet_points
}

Response:
{
  "code": 200,
  "data": {
    "summary": "本文档主要讨论了...",
    "keywords": ["关键词1", "关键词2"],
    "outline": [
      {"title": "第一章", "page": 1},
      {"title": "第二章", "page": 10}
    ],
    "tokens_used": 500
  }
}
```

### 7.4 图片模块

#### 7.4.1 图片理解
```
POST /api/v1/images/analyze
Authorization: Bearer <token>
Content-Type: multipart/form-data

Request:
- image: <图片文件> (jpg/png, max 10MB)
- question: "这张图片里有什么？" (可选，默认描述图片内容)
- model_id: 3 (可选，VLM模型ID)

Response:
{
  "code": 200,
  "data": {
    "description": "这张图片展示了一个现代化的办公室...",
    "objects": ["办公桌", "电脑", "椅子"],
    "text_content": "会议室A 预约中",
    "tokens_used": 150
  }
}
```

#### 7.4.2 生成图片
```
POST /api/v1/images/generate
Authorization: Bearer <token>
Content-Type: application/json

Request:
{
  "prompt": "string",          // 必填，图片描述
  "negative_prompt": "",     // 可选，负面描述
  "style": "realistic",       // 可选，realistic|anime|oil_painting|sketch
  "size": "1024x1024",       // 可选，1024x1024|768x1344|1344x768
  "num_images": 1,            // 可选，1-4
  "model_id": 5               // 可选，文生图模型ID
}

Response:
{
  "code": 200,
  "data": {
    "task_id": "task_xxx",
    "status": "pending",
    "estimated_time": 30
  }
}
```

#### 7.4.3 查询生成进度
```
GET /api/v1/images/generate/{task_id}
Authorization: Bearer <token>

Response:
{
  "code": 200,
  "data": {
    "task_id": "task_xxx",
    "status": "completed",     // pending|processing|completed|failed
    "progress": 100,
    "images": [
      {
        "url": "https://oss.example.com/images/xxx.png",
        "width": 1024,
        "height": 1024
      }
    ],
    "created_at": "2026-07-13T21:38:00Z",
    "completed_at": "2026-07-13T21:38:30Z"
  }
}
```

### 7.5 搜索模块

#### 7.5.1 联网搜索
```
POST /api/v1/search
Authorization: Bearer <token>
Content-Type: application/json
Accept: text/event-stream

Request:
{
  "query": "string",           // 必填，搜索关键词
  "mode": "quick",            // 可选，quick|deep，默认quick
  "scope": "general",         // 可选，general|news|academic|baike
  "num_results": 10           // 可选，返回结果数，默认10
}

Response (SSE):
event: search_result
data: {"results": [{"title": "...", "url": "...", "snippet": "...", "source": "百度"}]}

event: message
data: {"chunk": "根据搜索结果", "finish_reason": null}

event: message
data: {"chunk": "", "finish_reason": "stop", "citations": [{"index": 1, "url": "..."}]}
```

### 7.6 模型管理模块（管理员）

#### 7.6.1 获取模型列表
```
GET /api/v1/admin/models?is_active=&provider=
Authorization: Bearer <admin_token>

Response:
{
  "code": 200,
  "data": {
    "total": 10,
    "items": [
      {
        "id": 1,
        "name": "DeepSeek-V3",
        "provider": "deepseek",
        "model_code": "deepseek-chat",
        "is_active": true,
        "priority": 5,
        "cost_per_1k_input": 0.002,
        "cost_per_1k_output": 0.008,
        "supports_chat": true,
        "supports_image_understand": false,
        "created_at": "2026-07-01T00:00:00Z"
      }
    ]
  }
}
```

#### 7.6.2 添加模型
```
POST /api/v1/admin/models
Authorization: Bearer <admin_token>
Content-Type: application/json

Request:
{
  "name": "DeepSeek-V3",
  "provider": "deepseek",
  "model_code": "deepseek-chat",
  "base_url": "https://api.deepseek.com/v1",
  "api_key": "sk-xxxxxxxx",
  "max_tokens": 8192,
  "temperature": 0.7,
  "priority": 5,
  "cost_per_1k_input": 0.002,
  "cost_per_1k_output": 0.008,
  "supports_chat": true,
  "supports_image_understand": false,
  "supports_image_generate": false,
  "supports_document": true,
  "supports_voice": false,
  "description": "DeepSeek V3通用对话模型"
}

Response:
{
  "code": 200,
  "data": {
    "id": 1,
    "name": "DeepSeek-V3",
    "status": "active"
  }
}
```

#### 7.6.3 获取用量统计
```
GET /api/v1/admin/usage?start_date=2026-07-01&end_date=2026-07-31&group_by=model
Authorization: Bearer <admin_token>

Response:
{
  "code": 200,
  "data": {
    "summary": {
      "total_tokens": 10000000,
      "total_cost": 150.50,
      "total_requests": 5000
    },
    "details": [
      {
        "model_id": 1,
        "model_name": "DeepSeek-V3",
        "prompt_tokens": 5000000,
        "completion_tokens": 3000000,
        "total_tokens": 8000000,
        "cost": 100.00,
        "requests": 3000
      }
    ]
  }
}
```

---

## 8. 非功能需求

### 8.1 性能需求

| 指标 | 目标值 | 测量方法 | 优先级 |
|------|--------|----------|--------|
| 首屏加载时间 | <2秒 | Lighthouse | P0 |
| API响应时间(P50) | <500ms | Prometheus | P0 |
| API响应时间(P99) | <2秒 | Prometheus | P0 |
| 流式首字延迟（快速模式） | <1秒 | 前端计时 | P0 |
| 流式首字延迟（深度模式） | <3秒 | 前端计时 | P0 |
| 并发用户数 | 10000+ | 压力测试 | P1 |
| 消息吞吐量 | 1000 TPS | 压力测试 | P1 |
| 语音转文字延迟 | <3秒 | 前端计时 | P1 |
| 图片生成时间 | <30秒 | 后端计时 | P1 |
| 文档解析速度 | <10秒/10MB | 后端计时 | P1 |
| 向量检索延迟 | <100ms | 后端计时 | P1 |

### 8.2 可用性需求

| 指标 | 目标值 | 说明 |
|------|--------|------|
| 系统可用性 | 99.9% | 年度可用性目标，允许8.76小时停机 |
| 故障恢复时间(RTO) | <30分钟 | 服务中断后恢复时间 |
| 数据恢复时间(RPO) | <5分钟 | 数据丢失容忍时间 |
| 计划维护窗口 | 每周二 02:00-04:00 | 低峰期维护 |
| 降级策略 | 模型故障自动切换 | 单点故障不影响核心功能 |

### 8.3 扩展性需求

| 场景 | 扩展策略 | 目标 |
|------|----------|------|
| 用户增长 | 水平扩展FastAPI实例 | 支持10万+日活 |
| 数据增长 | MySQL分库分表 + 归档 | 支持10亿级消息 |
| 文档增长 | 对象存储 + CDN | 支持PB级存储 |
| 向量增长 | Milvus集群扩展 | 支持十亿级向量 |
| 流量峰值 | 自动伸缩(HPA) | 3分钟内扩容2倍 |

### 8.4 兼容性需求

| 平台 | 最低版本 | 说明 |
|------|----------|------|
| Chrome | 90+ | 主要开发浏览器 |
| Firefox | 88+ | 兼容支持 |
| Safari | 14+ | Mac/iOS兼容 |
| Edge | 90+ | 兼容支持 |
| iOS Safari | 14+ | 移动端主要平台 |
| Android Chrome | 90+ | 移动端主要平台 |
| 微信内置浏览器 | 最新版 | 微信小程序兼容 |

### 8.5 国际化需求

| 需求 | 优先级 | 说明 |
|------|--------|------|
| 简体中文 | P0 | 首发语言 |
| 繁体中文 | P1 | 港澳台用户 |
| 英文 | P1 | 海外用户 |
| 日文 | P2 | 日本市场 |
| 多语言切换 | P1 | 用户可手动切换 |
| 时区适配 | P1 | 按用户时区显示时间 |

---

## 9. 安全与合规

### 9.1 数据安全

| 安全措施 | 实施方式 | 优先级 |
|----------|----------|--------|
| 传输加密 | TLS 1.3，HSTS | P0 |
| 存储加密 | AES-256-GCM | P0 |
| API Key加密 | 数据库层AES加密 | P0 |
| 密码安全 | bcrypt/argon2哈希 | P0 |
| 敏感数据脱敏 | 日志/前端展示脱敏 | P0 |
| 数据备份 | 每日全量+实时增量 | P0 |
| 异地灾备 | 跨可用区部署 | P1 |
| 数据保留策略 | 用户删除后30天清除 | P1 |

### 9.2 访问控制

| 控制措施 | 实施方式 | 优先级 |
|----------|----------|--------|
| 身份认证 | JWT + Refresh Token | P0 |
| 权限控制 | RBAC（用户/管理员/超级管理员） | P0 |
| 接口限流 | 按用户/全局限流（Redis令牌桶） | P0 |
| IP白名单 | 企业版支持IP限制 | P1 |
| 操作审计 | 全量操作日志记录 | P1 |
| 会话管理 | 单点登录、强制下线 | P1 |

### 9.3 内容安全

| 措施 | 实施方式 | 优先级 |
|------|----------|--------|
| 输入过滤 | 敏感词过滤、SQL注入防护 | P0 |
| 输出审核 | AI生成内容合规检查 | P0 |
| 文件上传安全 | 类型校验、病毒扫描、沙箱执行 | P0 |
| 图片审核 | 涉黄/涉暴/涉政检测 | P1 |
| 用户举报 | 一键举报+人工审核 | P1 |

### 9.4 合规要求

| 法规 | 要求 | 实施措施 |
|------|------|----------|
| 《网络安全法》 | 数据本地化存储 | 国内云服务部署 |
| 《数据安全法》 | 数据分类分级 | 敏感数据标记与加密 |
| 《个人信息保护法》 | 用户同意、最小必要 | 隐私协议、数据导出/删除 |
| 《生成式AI服务管理暂行办法》 | 内容标识、安全评估 | 生成内容水印、备案 |
| GDPR（如涉及欧盟用户） | 数据可携带、被遗忘权 | 数据导出/删除接口 |

---

## 10. 开发计划与里程碑

### 10.1 总体时间线

```
Week 1-2    Week 3-4    Week 5-6    Week 7-8    Week 9-10   Week 11-12
[基础架构]  [智能对话]  [图片模块]  [文档模块]  [搜索模块]  [模型管理]
    │           │           │           │           │           │
    ▼           ▼           ▼           ▼           ▼           ▼
 数据库      文本对话    图片上传    多格式上传   实时搜索    模型配置
 API框架     流式输出    图片理解    内容解析    信源标注    用量统计
 用户认证     语音交互    文生图      RAG问答     垂直搜索    成本预警
 项目搭建     会话管理    画廊管理    摘要生成    搜索历史    系统优化
```

### 10.2 详细里程碑

#### 里程碑M1：基础架构搭建（Week 1-2）

| 任务 | 负责人 | 交付物 | 验收标准 |
|------|--------|--------|----------|
| 项目脚手架搭建 | 前端/后端 | Git仓库、CI/CD流水线 | 代码提交触发自动构建 |
| 数据库设计与搭建 | 后端 | MySQL schema、迁移脚本 | 所有表创建成功，外键约束正确 |
| 基础API框架 | 后端 | FastAPI项目结构、中间件 | Swagger文档可访问 |
| 用户认证模块 | 后端 | 注册/登录/Token刷新API | Postman测试通过 |
| 前端项目初始化 | 前端 | Vue3+Element Plus+Pinia | 页面可正常访问 |
| 基础UI框架 | 前端 | 布局组件、主题系统 | 深色主题可切换 |

**M1验收标准**：
- [ ] 前后端项目可独立运行
- [ ] 用户注册/登录流程完整
- [ ] 数据库连接正常，ORM操作无误
- [ ] CI/CD流水线构建成功

#### 里程碑M2：AI智能对话模块（Week 3-4）

| 任务 | 负责人 | 交付物 | 验收标准 |
|------|--------|--------|----------|
| 模型接入网关 | 后端 | 多模型统一调用接口 | 至少接入2个模型 |
| 流式对话API | 后端 | SSE接口 | 首字延迟<1秒 |
| 会话管理API | 后端 | CRUD接口 | 支持分页、搜索 |
| 对话页面 | 前端 | 消息列表、输入框 | Markdown渲染正常 |
| 流式渲染 | 前端 | SSE客户端 | 打字机效果流畅 |
| 语音输入 | 前端+后端 | 录音+识别 | 中文识别率>90% |
| 语音播报 | 前端+后端 | TTS合成 | 语速可调 |

**M2验收标准**：
- [ ] 文本对话流畅，支持Markdown
- [ ] 流式输出无明显卡顿
- [ ] 语音输入/输出可用
- [ ] 会话历史可正常管理

#### 里程碑M3：AI图片模块（Week 5-6）

| 任务 | 负责人 | 交付物 | 验收标准 |
|------|--------|--------|----------|
| 图片上传服务 | 后端 | OSS/COS上传接口 | 10MB图片上传<5秒 |
| 图片理解API | 后端 | VLM调用接口 | 图片描述准确 |
| 文生图API | 后端 | 异步生成任务 | 生成时间<30秒 |
| 图片上传组件 | 前端 | 拖拽上传、预览 | 支持多图上传 |
| 图片理解界面 | 前端 | 图文对话 | 图片与文字并排展示 |
| AI绘画界面 | 前端 | 提示词输入、风格选择 | 生成进度实时显示 |
| 图片画廊 | 前端 | 历史管理 | 支持分类、下载 |

**M3验收标准**：
- [ ] 图片上传、理解功能可用
- [ ] 文生图生成质量可接受
- [ ] 画廊管理功能完整

#### 里程碑M4：文档解析模块（Week 7-8）

| 任务 | 负责人 | 交付物 | 验收标准 |
|------|--------|--------|----------|
| 文档解析引擎 | 后端 | 多格式解析器 | 5种格式解析成功 |
| 文档切片服务 | 后端 | 智能切片算法 | 语义完整率>90% |
| 向量存储 | 后端 | Milvus集成 | 检索准确率>85% |
| RAG问答API | 后端 | 文档问答接口 | 回答引用原文 |
| 文档上传组件 | 前端 | 批量上传、进度条 | 10文件并行上传 |
| 文档管理页面 | 前端 | 列表、文件夹、搜索 | 支持分页、筛选 |
| 文档问答界面 | 前端 | 问答面板、原文高亮 | 引用可点击跳转 |
| 摘要生成 | 前端+后端 | 一键摘要 | 摘要覆盖率>80% |

**M4验收标准**：
- [ ] 5种格式文档可正常解析
- [ ] 文档问答准确引用原文
- [ ] 摘要生成质量可接受

#### 里程碑M5：联网搜索模块（Week 9-10）

| 任务 | 负责人 | 交付物 | 验收标准 |
|------|--------|--------|----------|
| 搜索API集成 | 后端 | 多搜索引擎接入 | 至少接入2个引擎 |
| 结果聚合算法 | 后端 | 去重、排序、评分 | 去重准确率>90% |
| 网页抓取服务 | 后端 | Playwright抓取 | 正文提取完整 |
| 搜索开关组件 | 前端 | 对话中开启/关闭搜索 | 状态同步正确 |
| 搜索结果展示 | 前端 | 信源卡片、引用标注 | 链接可点击跳转 |
| 搜索历史页面 | 前端 | 历史记录、重新搜索 | 支持导出 |

**M5验收标准**：
- [ ] 搜索结果包含最新信息（<24小时）
- [ ] 每条信息可溯源
- [ ] 深度搜索至少检索10个来源

#### 里程碑M6：模型管理与系统优化（Week 11-12）

| 任务 | 负责人 | 交付物 | 验收标准 |
|------|--------|--------|----------|
| 模型管理后台 | 后端 | CRUD、配置、路由 | 模型切换<5秒 |
| 用量统计系统 | 后端 | 多维度统计 | 实时更新 |
| 成本预警系统 | 后端 | 阈值告警 | 邮件/短信通知 |
| 健康监控 | 后端 | 自动故障切换 | 切换时间<5秒 |
| 管理后台界面 | 前端 | 模型列表、用量图表 | ECharts可视化 |
| 性能优化 | 全栈 | 缓存、连接池、CDN | P99响应<2秒 |
| 安全加固 | 后端 | 审计、加密、限流 | 渗透测试通过 |
| 文档完善 | 产品 | API文档、用户手册 | Swagger+Markdown |

**M6验收标准**：
- [ ] 模型管理功能完整
- [ ] 用量统计准确
- [ ] 系统可用性>99.9%
- [ ] 安全审计无高危漏洞

### 10.3 发布计划

| 阶段 | 版本 | 时间 | 范围 | 目标用户 |
|------|------|------|------|----------|
| 内测版 | v0.1.0 | Week 6 | 对话+图片 | 内部团队 |
| 封闭测试 | v0.5.0 | Week 8 | 核心4模块 | 种子用户100人 |
| 公测版 | v0.9.0 | Week 10 | 全部功能 | 公测用户5000人 |
| 正式版 | v1.0.0 | Week 12 | 全部功能 | 全量开放 |
| 迭代版 | v1.1.0 | Week 14 | 性能优化+新功能 | 全量用户 |

---

## 11. 风险评估与应对

### 11.1 技术风险

| 风险 | 可能性 | 影响 | 应对措施 |
|------|--------|------|----------|
| 模型API不稳定 | 高 | 高 | 多模型fallback，本地缓存，降级策略 |
| 流式输出性能瓶颈 | 中 | 高 | 连接池优化，SSE长连接管理，CDN加速 |
| 文档解析准确性不足 | 中 | 中 | 多解析器对比，人工审核机制，持续优化 |
| 向量检索召回率低 | 中 | 中 | 多路召回，重排序模型，Embedding微调 |
| 大文件上传超时 | 中 | 中 | 分片上传，断点续传，异步处理 |
| 并发高时系统崩溃 | 低 | 高 | 限流熔断，自动扩容，负载均衡 |

### 11.2 业务风险

| 风险 | 可能性 | 影响 | 应对措施 |
|------|--------|------|----------|
| 模型成本超预算 | 高 | 高 | 用量监控，成本预警，模型路由优化 |
| 用户增长不及预期 | 中 | 高 | 免费额度吸引，口碑传播，企业合作 |
| 竞品快速迭代 | 高 | 中 | 敏捷开发，用户反馈快速响应，差异化 |
| 内容合规问题 | 中 | 高 | 内容审核，敏感词过滤，人工审核机制 |
| 数据隐私投诉 | 低 | 高 | 隐私协议透明，数据最小化，用户可控 |

### 11.3 资源风险

| 风险 | 可能性 | 影响 | 应对措施 |
|------|--------|------|----------|
| 核心人员离职 | 低 | 高 | 代码文档完善，知识共享，备份负责人 |
| 第三方服务涨价 | 中 | 中 | 多供应商策略，合同锁价，自建备选 |
| 云服务故障 | 低 | 高 | 多云部署，跨可用区，定期灾备演练 |

---

## 12. 附录

### 12.1 术语表

| 术语 | 英文 | 定义 |
|------|------|------|
| 大语言模型 | LLM | 基于Transformer架构的大规模预训练语言模型 |
| 检索增强生成 | RAG | 结合向量检索与LLM生成的技术架构 |
| 流式输出 | Streaming | 逐字/逐句返回生成结果，而非一次性返回 |
| 视觉语言模型 | VLM | 同时理解图像和文本的多模态模型 |
| Embedding | 嵌入 | 将文本/图像转换为高维向量的技术 |
| Token | 令牌 | 模型处理文本的最小单位，约1-2个汉字 |
| SSE | Server-Sent Events | 服务器向客户端推送实时数据的技术 |
| Fallback | 降级 | 主服务故障时自动切换到备用服务 |
| RBAC | 基于角色的访问控制 | 按角色分配权限的访问控制模型 |

### 12.2 参考文档

| 文档 | 链接 | 说明 |
|------|------|------|
| FastAPI官方文档 | https://fastapi.tiangolo.com | 后端框架参考 |
| Vue3官方文档 | https://vuejs.org | 前端框架参考 |
| Element Plus | https://element-plus.org | UI组件库参考 |
| DeepSeek API文档 | https://platform.deepseek.com | 模型API参考 |
| 通义千问API文档 | https://help.aliyun.com | 模型API参考 |
| LangChain文档 | https://python.langchain.com | RAG框架参考 |
| Milvus文档 | https://milvus.io | 向量数据库参考 |

### 12.3 模型API配置示例

```json
{
  "models": [
    {
      "id": 1,
      "name": "DeepSeek-V3",
      "provider": "deepseek",
      "model_code": "deepseek-chat",
      "base_url": "https://api.deepseek.com/v1",
      "api_key": "${DEEPSEEK_API_KEY}",
      "max_tokens": 8192,
      "temperature": 0.7,
      "priority": 5,
      "cost_per_1k_input": 0.002,
      "cost_per_1k_output": 0.008,
      "supports_chat": true,
      "supports_document": true,
      "modes": ["fast", "deep"]
    },
    {
      "id": 2,
      "name": "豆包-Lite",
      "provider": "doubao",
      "model_code": "doubao-lite-4k",
      "base_url": "https://ark.cn-beijing.volces.com/api/v3",
      "api_key": "${DOUBAO_API_KEY}",
      "max_tokens": 4096,
      "temperature": 0.7,
      "priority": 8,
      "cost_per_1k_input": 0.001,
      "cost_per_1k_output": 0.003,
      "supports_chat": true,
      "modes": ["fast"]
    },
    {
      "id": 3,
      "name": "DeepSeek-R1",
      "provider": "deepseek",
      "model_code": "deepseek-reasoner",
      "base_url": "https://api.deepseek.com/v1",
      "api_key": "${DEEPSEEK_API_KEY}",
      "max_tokens": 8192,
      "temperature": 0.7,
      "priority": 7,
      "cost_per_1k_input": 0.004,
      "cost_per_1k_output": 0.016,
      "supports_chat": true,
      "supports_document": true,
      "modes": ["deep"]
    },
    {
      "id": 4,
      "name": "通义Qwen-VL-Max",
      "provider": "aliyun",
      "model_code": "qwen-vl-max",
      "base_url": "https://dashscope.aliyuncs.com/api/v1",
      "api_key": "${DASHSCOPE_API_KEY}",
      "max_tokens": 2048,
      "temperature": 0.7,
      "priority": 5,
      "cost_per_1k_input": 0.02,
      "cost_per_1k_output": 0.02,
      "supports_chat": true,
      "supports_image_understand": true,
      "modes": ["fast", "deep"]
    },
    {
      "id": 5,
      "name": "通义万相",
      "provider": "aliyun",
      "model_code": "wanx-v1",
      "base_url": "https://dashscope.aliyuncs.com/api/v1",
      "api_key": "${DASHSCOPE_API_KEY}",
      "priority": 5,
      "cost_per_image": 0.16,
      "supports_image_generate": true,
      "modes": []
    },
    {
      "id": 6,
      "name": "Kimi K2.6",
      "provider": "moonshot",
      "model_code": "kimi-k2-6",
      "base_url": "https://api.moonshot.cn/v1",
      "api_key": "${MOONSHOT_API_KEY}",
      "max_tokens": 8192,
      "temperature": 0.7,
      "priority": 6,
      "cost_per_1k_input": 0.012,
      "cost_per_1k_output": 0.012,
      "supports_chat": true,
      "supports_document": true,
      "modes": ["deep"]
    }
  ]
}
```

### 12.4 环境变量配置模板

```bash
# 应用配置
APP_NAME=SmartOffice AI
APP_ENV=production
APP_DEBUG=false
APP_PORT=8000
APP_SECRET_KEY=your-secret-key-here

# 数据库
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=smartoffice
MYSQL_PASSWORD=your-db-password
MYSQL_DATABASE=smartoffice

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=your-redis-password
REDIS_DB=0

# 向量数据库
MILVUS_HOST=localhost
MILVUS_PORT=19530
MILVUS_COLLECTION=smartoffice_docs

# 对象存储
OSS_ACCESS_KEY_ID=your-access-key
OSS_ACCESS_KEY_SECRET=your-secret-key
OSS_BUCKET=smartoffice-files
OSS_ENDPOINT=oss-cn-beijing.aliyuncs.com

# 模型API Keys
DEEPSEEK_API_KEY=your-api-key
DOUBAO_API_KEY=your-doubao-key
DASHSCOPE_API_KEY=your-api-key
MOONSHOT_API_KEY=your-api-key
BAIDU_API_KEY=your-baidu-key
XINGHUO_API_KEY=your-xinghuo-key

# 搜索API
BAIDU_SEARCH_API_KEY=your-baidu-search-key
BING_SEARCH_API_KEY=your-bing-search-key

# 语音API
XUNFEI_APP_ID=your-xunfei-app-id
XUNFEI_API_KEY=your-xunfei-api-key
XUNFEI_API_SECRET=your-xunfei-api-secret

# 监控
SENTRY_DSN=https://your-sentry-dsn
PROMETHEUS_PORT=9090
```

---

## 文档签署

| 角色 | 姓名 | 签署日期 | 意见 |
|------|------|----------|------|
| 产品经理 | | | |
| 技术负责人 | | | |
| UI/UX设计师 | | | |
| 测试负责人 | | | |
| 项目总监 | | | |

---

*本文档为SmartOffice AI智能办公助手的产品需求文档（PRD），所有内容受公司保密协议保护，未经授权不得对外传播。*

**文档版本：v1.0.0**
**最后更新：2026-07-13**
