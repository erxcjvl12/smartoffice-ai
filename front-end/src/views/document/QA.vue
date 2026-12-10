<script setup lang="ts">
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useDocumentStore } from '../../stores/document'
import { useChatStore } from '../../stores/chat'
import { useUiStore } from '../../stores/ui'
import MessageBubbleAI from '../../components/MessageBubbleAI.vue'
import MessageBubbleUser from '../../components/MessageBubbleUser.vue'
import ChatComposer from '../../components/ChatComposer.vue'
import FileIcon from '../../components/document/FileIcon.vue'
import UiIcon from '../../components/UiIcon.vue'

const route = useRoute()
const router = useRouter()
const doc = useDocumentStore()
const chat = useChatStore()
const ui = useUiStore()

const messagesEl = ref<HTMLDivElement | null>(null)

onMounted(() => {
  const id = route.params.id as string
  if (id) doc.selectDoc(id)
  if (!chat.currentSession) {
    chat.createSession('文档问答')
  }
})

const current = computed(() => doc.currentDoc)
const messages = computed(() => chat.currentSession?.messages ?? [])

const SAMPLE_SOURCES = [
  { id: 'r1', index: 1, page: 3, text: '甲方应在合同签订后 7 个工作日内向乙方支付合同总价 30% 的预付款，合计人民币 360,000 元。' },
  { id: 'r2', index: 2, page: 5, text: '乙方应于 2026 年 9 月 30 日前完成全部产品的交付，并提供 12 个月的免费质保服务。' },
  { id: 'r3', index: 3, page: 8, text: '任一方违约应按合同总价 5% 向守约方支付违约金，并赔偿因此造成的直接经济损失。' },
]

function scrollToBottom(): void {
  void nextTick(() => {
    if (messagesEl.value) {
      messagesEl.value.scrollTo({ top: messagesEl.value.scrollHeight, behavior: 'smooth' })
    }
  })
}

watch(() => messages.value.length, scrollToBottom)
watch(() => messages.value[messages.value.length - 1]?.content, scrollToBottom)

function back(): void {
  if (current.value) router.push({ name: 'document-detail', params: { id: current.value.id } })
  else router.push({ name: 'document-library' })
}

function askSuggested(q: string): void {
  void chat.streamReply(q)
}
</script>

<template>
  <div class="qa-page">
    <header class="bar">
      <button class="back" @click="back">
        <UiIcon name="arrow_back" :size="18" />
        <span>返回文档</span>
      </button>
      <div v-if="current" class="context">
        <FileIcon :type="current.type" :size="20" />
        <span>基于 <strong>《{{ current.name }}》</strong> 回答</span>
        <span class="seg">{{ current.segments || 0 }} 段</span>
      </div>
    </header>

    <div v-if="messages.length === 0" class="empty">
      <div class="intro">
        <FileIcon v-if="current" :type="current.type" :size="48" />
        <h2>开始提问</h2>
        <p>向 AI 询问任何关于此文档的问题</p>
      </div>
      <div class="suggested">
        <h3>推荐问题</h3>
        <button class="sug-item" @click="askSuggested('这份合同的总金额是多少？分几期支付？')">
          <UiIcon name="payments" :size="16" />
          <span>这份合同的总金额是多少？分几期支付？</span>
        </button>
        <button class="sug-item" @click="askSuggested('双方的违约责任是怎么约定的？')">
          <UiIcon name="gavel" :size="16" />
          <span>双方的违约责任是怎么约定的？</span>
        </button>
        <button class="sug-item" @click="askSuggested('乙方需要在什么时候完成交付？')">
          <UiIcon name="schedule" :size="16" />
          <span>乙方需要在什么时候完成交付？</span>
        </button>
        <button class="sug-item" @click="askSuggested('这份合同有哪些关键风险点？')">
          <UiIcon name="warning" :size="16" />
          <span>这份合同有哪些关键风险点？</span>
        </button>
      </div>
    </div>

    <div v-else ref="messagesEl" class="messages">
      <div class="messages-inner">
        <MessageBubbleUser
          v-for="m in messages.filter(x => x.role === 'user')"
          :key="m.id"
          :message="m"
        />
        <div v-for="m in messages.filter(x => x.role === 'assistant')" :key="m.id" class="ai-block">
          <MessageBubbleAI
            :message="m"
            @stop="chat.stopStreaming()"
            @regenerate="() => {}"
            @feedback="() => {}"
            @speak="() => {}"
            @copy="ui.pushToast('已复制', 'success')"
          />
          <!-- 引用原文 -->
          <div v-if="m.status === 'done'" class="sources">
            <div class="sources-head">📎 引用原文</div>
            <div
              v-for="s in SAMPLE_SOURCES"
              :key="s.id"
              class="source"
              @click="ui.pushToast(`已定位到第 ${s.page} 页`, 'info')"
            >
              <span class="ref-tag">引用 {{ s.index }} [p.{{ s.page }}]</span>
              <p class="ref-text">{{ s.text }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="composer-wrap">
      <ChatComposer />
    </div>
  </div>
</template>

<style scoped>
.qa-page {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: var(--bg-page);
}

.bar {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 12px 24px;
  border-bottom: 1px solid var(--border-base);
  background: var(--bg-card);
  flex: none;
}

.back {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: var(--radius-md);
  font-size: 13px;
  color: var(--text-secondary);
  transition: all 200ms;
}

.back:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.context {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  background: var(--bg-brand-soft);
  border: 1px solid rgba(99, 102, 241, 0.3);
  border-radius: var(--radius-full);
  font-size: 13px;
  color: var(--brand-primary);
}

.context strong {
  color: var(--text-primary);
  font-weight: 600;
}

.context .seg {
  font-size: 11px;
  color: var(--text-secondary);
  margin-left: 4px;
}

.empty {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 24px;
  gap: 32px;
}

.intro {
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  color: var(--text-secondary);
}

.intro h2 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 8px 0 0;
}

.intro p { margin: 0; }

.suggested {
  width: 100%;
  max-width: 560px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.suggested h3 {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  margin: 0 0 8px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.sug-item {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  padding: 12px 16px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  font-size: 14px;
  color: var(--text-primary);
  text-align: left;
  transition: all 200ms;
}

.sug-item :deep(.material-symbols-outlined) {
  color: var(--brand-primary);
}

.sug-item:hover {
  background: var(--bg-hover);
  border-color: var(--brand-primary);
  transform: translateX(2px);
}

.messages {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 24px;
}

.messages-inner {
  max-width: 800px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.ai-block { display: flex; flex-direction: column; gap: 8px; }

.sources {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 8px;
  padding-left: 48px;
}

.sources-head {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.source {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 12px 16px;
  background: var(--bg-page);
  border-left: 3px solid var(--brand-primary);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all 200ms;
}

.source:hover {
  background: var(--bg-hover);
}

.ref-tag {
  font-size: 11px;
  font-weight: 600;
  color: var(--brand-primary);
}

.ref-text {
  font-size: 13px;
  line-height: 1.6;
  color: var(--text-primary);
  margin: 0;
}

.composer-wrap {
  flex: none;
  padding: 0 24px 16px;
}
</style>
