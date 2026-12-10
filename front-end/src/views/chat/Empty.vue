<script setup lang="ts">
import { useChatStore } from '../../stores/chat'
import { useUiStore } from '../../stores/ui'
import { useRouter } from 'vue-router'
import UiIcon from '../../components/UiIcon.vue'

const chat = useChatStore()
const ui = useUiStore()
const router = useRouter()

const capabilities = [
  { title: '智能对话', description: '多轮上下文理解，流畅自然。', icon: 'forum', color: '#6366F1' },
  { title: '图片理解', description: '精准识别图像、提取文字与数据。', icon: 'image_search', color: '#8B5CF6' },
  { title: '文档解析', description: '极速阅读长文档，提炼核心摘要。', icon: 'description', color: '#3B82F6' },
  { title: '联网搜索', description: '实时接入全网数据与行业报告。', icon: 'public', color: '#10B981' },
  { title: '快速模式', description: '极速响应，适合简单问答与短文案。', icon: 'bolt', color: '#F59E0B' },
  { title: '深度模式', description: '高级推理，适合复杂逻辑与代码。', icon: 'search', color: '#3B82F6' },
]

const suggestions = [
  { icon: 'edit_document', text: '🚀 帮我写一份产品发布会周报' },
  { icon: 'analytics', text: '📊 总结 Q2 财务报告的核心数据' },
  { icon: 'lightbulb', text: '💡 头脑风暴：智能办公助手的创新功能' },
  { icon: 'mail', text: '📝 帮我起草一封项目延期通知邮件' },
  { icon: 'trending_up', text: '🔍 深度分析最新的 AI 行业趋势' },
  { icon: 'picture_as_pdf', text: '📄 解析这份 PDF 合同的关键条款' },
]

function ask(text: string): void {
  const id = chat.createSession('新对话')
  chat.selectSession(id)
  chat.appendMessage({ role: 'user', content: text })
  void chat.streamReply(text)
  ui.pushToast('已创建新对话', 'success')
  router.push({ name: 'chat' })
}

function openCapability(action: string): void {
  switch (action) {
    case 'image':
      router.push({ name: 'image-painting' })
      break
    case 'doc':
      router.push({ name: 'document-library' })
      break
    case 'quick':
      ask('快速帮我翻译这段英文：Hello World')
      break
    case 'deep':
      ask('深度分析下 2026 年 AI 行业的关键趋势')
      break
    default:
      // chat fallback
      ask('你好')
  }
}
</script>

<template>
  <div class="chat-empty">
    <div class="intro">
      <div class="logo">
        <span class="material-symbols-outlined">rocket_launch</span>
      </div>
      <h1>你好，我是 <span class="grad">SmartOffice AI</span></h1>
      <p>你的智能办公助手，支持以下能力：</p>
    </div>

    <div class="capability-grid">
      <button
        v-for="(c, i) in capabilities"
        :key="c.title"
        class="capability-card"
        @click="openCapability(['doc', 'image', 'doc', 'chat', 'quick', 'deep'][i])"
      >
        <span class="capability-icon" :style="{ background: c.color + '26', color: c.color }">
          <UiIcon :name="c.icon" :size="32" />
        </span>
        <strong>{{ c.title }}</strong>
        <p>{{ c.description }}</p>
      </button>
    </div>

    <div class="suggestions">
      <div class="divider"></div>
      <h2>
        <UiIcon name="emoji_objects" :size="20" />
        <span>你可以这样问我：</span>
      </h2>
      <div class="list">
        <button
          v-for="s in suggestions"
          :key="s.text"
          class="suggestion-item"
          @click="ask(s.text)"
        >
          <span class="text">{{ s.text }}</span>
          <UiIcon name="arrow_forward" :size="16" className="arrow" />
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.chat-empty {
  width: 100%;
  max-width: 720px;
  margin: 0 auto;
  /* 顶部：10vh → 40px，更紧凑 */
  /* 底部：32px → 200px，确保最后一条建议（PDF 合同等）可滚动至 composer-mask (200px) 之上完全可见 */
  padding: 40px 24px 200px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.intro {
  text-align: center;
  margin-bottom: 32px;
}

.logo {
  width: 56px;
  height: 56px;
  margin: 0 auto 16px;
  border-radius: var(--radius-xl);
  background: var(--brand-gradient);
  display: grid;
  place-items: center;
  box-shadow: 0 8px 24px rgba(99, 102, 241, 0.35);
  color: #FFFFFF;
}

.logo .material-symbols-outlined {
  font-size: 32px;
  font-variation-settings: 'FILL' 1, 'wght' 500;
}

.intro h1 {
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 8px;
  letter-spacing: -0.02em;
  line-height: 1.3;
}

.grad {
  background: linear-gradient(135deg, #c0c1ff 0%, #4ae176 100%);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}

.intro p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

.capability-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(200px, 1fr));
  gap: 16px;
  width: 100%;
  margin-bottom: 40px;
}

.capability-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  width: 100%;
  height: 120px;
  padding: 20px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-xl);
  transition: background 200ms, border-color 200ms, transform 200ms, box-shadow 200ms;
  cursor: pointer;
}

.capability-card:hover {
  background: var(--bg-hover);
  border-color: var(--brand-primary);
  transform: translateY(-4px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

.capability-card:active {
  transform: translateY(-2px) scale(0.97);
}

.capability-icon {
  width: 48px;
  height: 48px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-lg);
  margin-bottom: 12px;
}

.capability-card strong {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.capability-card p {
  font-size: 12px;
  color: var(--text-secondary);
  line-height: 1.4;
  margin: 0;
}

.suggestions {
  width: 100%;
  max-width: 600px;
}

.divider {
  width: 60%;
  height: 1px;
  background: var(--border-base);
  margin: 0 auto 24px;
}

.suggestions h2 {
  display: flex;
  align-items: center;
  gap: 8px;
  justify-content: center;
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0 0 16px;
  font-weight: 400;
}

.list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.suggestion-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  width: 100%;
  padding: 14px 20px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  text-align: left;
  color: var(--text-primary);
  font-size: 14px;
  line-height: 1.5;
  transition: background 200ms, border-color 200ms, padding 200ms;
  cursor: pointer;
}

/* 文字不截断：flex: 1 占满剩余空间，min-width: 0 允许收缩，word-break 避免长词溢出 */
.suggestion-item .text {
  flex: 1 1 auto;
  min-width: 0;
  word-break: break-word;
  white-space: normal;
}

.suggestion-item :deep(.arrow) {
  color: var(--text-disabled);
  flex: none;
  transition: color 200ms, transform 200ms;
}

.suggestion-item:hover {
  background: var(--bg-hover);
  border-color: var(--brand-primary);
  border-left-width: 3px;
  padding-left: calc(20px - 2px);
}

.suggestion-item:hover :deep(.arrow) {
  color: var(--brand-primary);
  transform: translateX(2px);
}

.suggestion-item:active {
  transform: scale(0.99);
}

@media (max-width: 900px) {
  .capability-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 540px) {
  .capability-grid {
    grid-template-columns: 1fr;
  }
}
</style>
