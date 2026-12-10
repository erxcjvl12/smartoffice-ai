<script setup lang="ts">
import { useRouter } from 'vue-router'
import UiIcon from './UiIcon.vue'

const emit = defineEmits<{ select: [value: string] }>()
const router = useRouter()

const capabilities = [
  { title: '智能对话', description: '多轮上下文理解，流畅自然。', icon: 'forum', color: '#6366F1' },
  { title: '图片理解', description: '精准识别图像、提取文字与数据。', icon: 'image_search', color: '#8B5CF6' },
  { title: '文档解析', description: '极速阅读长文档，提炼核心摘要。', icon: 'description', color: '#3B82F6' },
  { title: '联网搜索', description: '实时接入全网数据与行业报告。', icon: 'public', color: '#10B981' },
  { title: '快速模式', description: '极速响应，适合简单问答与短文案。', icon: 'bolt', color: '#F59E0B' },
  { title: '深度模式', description: '高级推理，适合复杂逻辑与代码。', icon: 'search', color: '#3B82F6' },
]

function go(name: string): void {
  router.push({ name })
}
</script>

<template>
  <section class="capability-grid" aria-label="能力卡片">
    <button class="capability-card" @click="go('chat')">
      <span class="capability-icon" style="background: rgba(99, 102, 241, 0.15); color: #6366F1;">
        <UiIcon name="forum" :size="32" />
      </span>
      <strong>智能对话</strong>
      <p>多轮上下文理解，流畅自然。</p>
    </button>
    <button class="capability-card" @click="go('image-painting')">
      <span class="capability-icon" style="background: rgba(139, 92, 246, 0.15); color: #8B5CF6;">
        <UiIcon name="image_search" :size="32" />
      </span>
      <strong>图片理解</strong>
      <p>精准识别图像、提取文字与数据。</p>
    </button>
    <button class="capability-card" @click="go('document-library')">
      <span class="capability-icon" style="background: rgba(59, 130, 246, 0.15); color: #3B82F6;">
        <UiIcon name="description" :size="32" />
      </span>
      <strong>文档解析</strong>
      <p>极速阅读长文档，提炼核心摘要。</p>
    </button>
    <button class="capability-card" @click="go('chat')">
      <span class="capability-icon" style="background: rgba(16, 185, 129, 0.15); color: #10B981;">
        <UiIcon name="public" :size="32" />
      </span>
      <strong>联网搜索</strong>
      <p>实时接入全网数据与行业报告。</p>
    </button>
    <button class="capability-card" @click="emit('select', '快速帮我翻译这段英文：Hello World')">
      <span class="capability-icon" style="background: rgba(245, 158, 11, 0.15); color: #F59E0B;">
        <UiIcon name="bolt" :size="32" />
      </span>
      <strong>快速模式</strong>
      <p>极速响应，适合简单问答与短文案。</p>
    </button>
    <button class="capability-card" @click="emit('select', '深度分析下 2026 年 AI 行业的关键趋势')">
      <span class="capability-icon" style="background: rgba(59, 130, 246, 0.15); color: #3B82F6;">
        <UiIcon name="search" :size="32" />
      </span>
      <strong>深度模式</strong>
      <p>高级推理，适合复杂逻辑与代码。</p>
    </button>
  </section>
</template>

<style scoped>
.capability-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--space-4);
  width: 100%;
  max-width: 720px;
  margin: 0 auto;
}

.capability-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  width: 200px;
  height: 120px;
  padding: var(--space-5);
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-xl);
  transition: background var(--dur-base), border-color var(--dur-base), transform var(--dur-base), box-shadow var(--dur-base);
}

.capability-card:hover {
  background: var(--bg-hover);
  border-color: var(--brand-primary);
  transform: translateY(-4px);
  box-shadow: var(--shadow-hover);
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
  margin-bottom: var(--space-3);
}

.capability-card strong {
  font-size: var(--fs-body);
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.capability-card p {
  font-size: var(--fs-body-sm);
  color: var(--text-secondary);
  line-height: 1.4;
  margin: 0;
}

@media (max-width: 900px) {
  .capability-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  .capability-card {
    width: 100%;
  }
}

@media (max-width: 540px) {
  .capability-grid {
    grid-template-columns: 1fr;
  }
}
</style>
