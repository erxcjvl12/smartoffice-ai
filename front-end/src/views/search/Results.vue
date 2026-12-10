<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUiStore } from '../../stores/ui'
import SourceCard from '../../components/SourceCard.vue'
import UiIcon from '../../components/UiIcon.vue'
import type { SourceRef } from '../../stores/chat'

const route = useRoute()
const router = useRouter()
const ui = useUiStore()

const query = ref((route.query.q as string) || 'AI 行业趋势 2026')
const activeTab = ref('all')
const tabs = [
  { id: 'all', label: '全部', count: 128 },
  { id: 'doc', label: '文档', count: 42 },
  { id: 'chat', label: '对话', count: 36 },
  { id: 'image', label: '图片', count: 28 },
  { id: 'web', label: '网页', count: 22 },
]

const sources = ref<SourceRef[]>([
  {
    index: 1,
    title: '2026 年中国 AI 行业发展白皮书：企业级应用加速落地',
    source: '36kr.com',
    publishedAt: '2026-07-10',
    summary: '报告显示，2026 年中国企业级 AI 市场规模达 1,200 亿元，同比增长 47%。智能客服、代码助手、文档解析成为三大主要应用场景。金融、政务、制造行业渗透率显著提升...',
    url: 'https://example.com/article/1',
  },
  {
    index: 2,
    title: 'Gartner 2026 AI Hype Cycle: Generative AI Reaches Plateau',
    source: 'gartner.com',
    publishedAt: '2026-07-08',
    summary: 'According to Gartner, Generative AI has reached the Plateau of Productivity, with enterprise adoption growing 35% year-over-year. Key findings include the rise of multi-modal models and AI agents...',
    url: 'https://example.com/article/2',
  },
  {
    index: 3,
    title: '深度分析：大模型在企业知识管理中的最佳实践',
    source: 'infoq.cn',
    publishedAt: '2026-07-05',
    summary: '本文深入探讨大模型在企业知识管理场景中的应用模式，包括 RAG 架构、多模态融合、Agent 协同等关键技术，并结合实际案例分析 ROI...',
    url: 'https://example.com/article/3',
  },
  {
    index: 4,
    title: 'McKinsey Report: The State of AI Adoption in 2026',
    source: 'mckinsey.com',
    publishedAt: '2026-07-02',
    summary: 'McKinsey\'s latest survey reveals 65% of organizations now use AI in at least one business function, up from 50% last year. Marketing, sales, and software development lead adoption...',
    url: 'https://example.com/article/4',
  },
  {
    index: 5,
    title: 'SmartOffice AI 内部调研：办公场景 AI 使用偏好分析',
    source: 'smartoffice.ai/blog',
    publishedAt: '2026-06-28',
    summary: '基于 10,000+ 用户行为数据，分析办公场景下的 AI 使用偏好。文档问答（38%）、代码生成（24%）、邮件起草（19%）是最高频使用场景...',
    url: 'https://example.com/article/5',
  },
])

function highlight(text: string): string {
  const q = query.value.trim()
  if (!q) return text
  return text.replace(new RegExp(`(${q})`, 'gi'), '<mark>$1</mark>')
}

function useInChat(s: SourceRef): void {
  ui.pushToast(`已在对话中引用「${s.title.slice(0, 16)}…」`, 'success')
  router.push({ name: 'chat' })
}

function loadMore(): void {
  ui.pushToast('已加载更多结果', 'info')
}
</script>

<template>
  <div class="search-page">
    <header class="head">
      <div class="search-bar">
        <UiIcon name="search" :size="18" className="sb-icon" />
        <input v-model="query" type="text" placeholder="搜索文档、对话、图片..." />
        <button v-if="query" class="clear" @click="query = ''" aria-label="清空">
          <UiIcon name="close" :size="16" />
        </button>
      </div>
      <div class="meta">
        找到 <strong>{{ sources.length * 25 }}</strong> 条结果，耗时 <strong>0.42</strong> 秒
      </div>
    </header>

    <nav class="tabs">
      <button
        v-for="t in tabs"
        :key="t.id"
        class="tab"
        :class="{ active: activeTab === t.id }"
        @click="activeTab = t.id"
      >
        {{ t.label }}
        <span class="count">{{ t.count }}</span>
      </button>
    </nav>

    <section class="results">
      <SourceCard
        v-for="s in sources"
        :key="s.index"
        :source="s"
        class="result-card"
      />
    </section>

    <footer class="more">
      <button class="btn-ghost" @click="loadMore">
        <UiIcon name="expand_more" :size="16" />
        <span>加载更多</span>
      </button>
    </footer>
  </div>
</template>

<style scoped>
.search-page {
  padding: 24px 32px 48px;
  max-width: 900px;
  margin: 0 auto;
  min-height: 100%;
}

.head {
  margin-bottom: 20px;
}

.search-bar {
  position: relative;
  display: flex;
  align-items: center;
  height: 48px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-xl);
  padding: 0 16px;
  margin-bottom: 12px;
  transition: border-color 200ms, box-shadow 200ms;
}

.search-bar:focus-within {
  border-color: var(--brand-primary);
  box-shadow: var(--shadow-focus);
}

.search-bar :deep(.sb-icon) {
  color: var(--text-disabled);
  margin-right: 8px;
}

.search-bar input {
  flex: 1;
  height: 100%;
  background: transparent;
  border: none;
  outline: none;
  font-size: 15px;
  color: var(--text-primary);
}

.search-bar input::placeholder {
  color: var(--text-disabled);
}

.clear {
  width: 24px;
  height: 24px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  color: var(--text-secondary);
  transition: all 200ms;
}

.clear:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.meta {
  font-size: 13px;
  color: var(--text-secondary);
  padding: 0 8px;
}

.meta strong {
  color: var(--brand-primary);
  font-weight: 600;
}

.tabs {
  display: flex;
  gap: 4px;
  margin-bottom: 20px;
  border-bottom: 1px solid var(--border-base);
}

.tab {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 10px 16px;
  font-size: 14px;
  font-weight: 500;
  color: var(--text-secondary);
  border-bottom: 2px solid transparent;
  transition: all 200ms;
}

.tab:hover {
  color: var(--text-primary);
}

.tab.active {
  color: var(--brand-primary);
  border-bottom-color: var(--brand-primary);
}

.tab .count {
  font-size: 11px;
  padding: 1px 6px;
  background: var(--bg-hover);
  border-radius: var(--radius-full);
  color: var(--text-secondary);
}

.tab.active .count {
  background: var(--bg-brand-soft);
  color: var(--brand-primary);
}

.results {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

:deep(.result-card) {
  padding: 16px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  cursor: pointer;
  transition: all 200ms;
  margin-bottom: 0;
}

:deep(.result-card:hover) {
  background: var(--bg-hover);
  border-color: var(--brand-primary);
  transform: translateY(-2px);
  box-shadow: var(--shadow-hover);
}

:deep(.result-card .index) {
  color: var(--brand-primary);
  font-weight: 600;
}

:deep(.result-card .title) {
  font-size: 16px;
  font-weight: 500;
  color: var(--text-link);
}

:deep(.result-card mark) {
  background: rgba(99, 102, 241, 0.2);
  color: var(--brand-primary);
  padding: 0 2px;
  border-radius: 2px;
}

.more {
  display: flex;
  justify-content: center;
  margin-top: 32px;
}

.btn-ghost {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 10px 20px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-full);
  font-size: 13px;
  color: var(--text-secondary);
  transition: all 200ms;
}

.btn-ghost:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
  border-color: var(--border-strong);
}
</style>
