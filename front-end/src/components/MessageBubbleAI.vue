<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import type { Message } from '../stores/chat'
import { useModelStore } from '../stores/model'
import { useUiStore } from '../stores/ui'
import { useTypewriter } from '../composables/useTypewriter'
import MarkdownRenderer from './MarkdownRenderer.vue'
import UiIcon from './UiIcon.vue'
import ThinkingChain from './chat/ThinkingChain.vue'

const props = defineProps<{ message: Message }>()
const emit = defineEmits<{
  stop: []
  typed: []
  feedback: [value: 'up' | 'down']
  speak: []
  copy: []
  regenerate: []
}>()

const model = useModelStore()
const ui = useUiStore()

const thinkingOpen = ref(true)
const showFullscreen = ref(false)

/** AI 正在流式输出 */
const isStreaming = computed(() => props.message.status === 'streaming')

/** 打字机：源 = 完整 content，显示 = 逐字推进的字符串 */
const fullSource = computed(() => props.message.content)
const { displayed, isTyping } = useTypewriter(fullSource, { cps: 30 })

// 每次打字机把新字符渲染到屏幕时通知父容器，父容器再做节流后的平滑滚底。
watch(
  displayed,
  (next, prev) => {
    if (next === prev) return
    if (isStreaming.value || isTyping.value) emit('typed')
  },
  { flush: 'post' }
)

const modelInfo = computed(() => model.models.find(m => m.id === props.message.modelId))

const time = computed(() => {
  const d = new Date(props.message.createdAt)
  return d.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
})

function copy(): void {
  if (navigator.clipboard) navigator.clipboard.writeText(props.message.content)
  ui.pushToast('已复制到剪贴板', 'success')
  emit('copy')
}

function stop(): void {
  emit('stop')
}
</script>

<template>
  <div class="ai-msg" :class="{ 'is-streaming': isStreaming }">
    <div class="avatar" :style="{ background: modelInfo?.providerColor || '#6366F1' }">
      <span>{{ (modelInfo?.name || 'AI').charAt(0) }}</span>
    </div>
    <div class="bubble">
      <header class="msg-head">
        <strong>{{ modelInfo?.name || 'SmartOffice AI' }}</strong>
        <span v-if="message.mode === 'quick'" class="tag tag-quick">
          <UiIcon name="bolt" :size="12" />快速
        </span>
        <span v-else class="tag tag-deep">
          <UiIcon name="search" :size="12" />深度
        </span>
        <span v-if="isStreaming" class="tag tag-live">
          <span class="live-dot" aria-hidden="true"></span>
          生成中
        </span>
      </header>

      <ThinkingChain
        v-if="message.thinking"
        :content="message.thinking"
        v-model:open="thinkingOpen"
      />

      <!-- 骨架屏：流式刚开始，还没有内容 -->
      <template v-if="isStreaming && !message.content">
        <div class="skeleton">
          <div class="line" style="width: 90%"></div>
          <div class="line" style="width: 75%"></div>
          <div class="line" style="width: 60%"></div>
          <button class="stop-btn" @click="stop">
            <UiIcon name="stop" :size="14" />
            <span>停止生成</span>
          </button>
        </div>
      </template>

      <!-- 打字机：Markdown 实时渲染 + 闪烁光标 -->
      <template v-else>
        <div class="msg-text-wrap">
          <MarkdownRenderer :content="displayed" />
          <!--
            打字光标：仅在打字机还在推进时显示（isTyping）
            流式结束（done/stopped/error）→ isTyping 自动 false → 光标消失
          -->
          <span
            v-if="isTyping"
            class="typing-cursor"
            aria-hidden="true"
          ></span>
        </div>
      </template>

      <footer class="msg-foot">
        <div class="actions">
          <button :class="{ active: message.feedback === 'up' }" aria-label="点赞" @click="emit('feedback', 'up')">
            <UiIcon name="thumb_up" :size="14" />
          </button>
          <button :class="{ active: message.feedback === 'down' }" aria-label="点踩" @click="emit('feedback', 'down')">
            <UiIcon name="thumb_down" :size="14" />
          </button>
          <button aria-label="语音播报" @click="emit('speak')">
            <UiIcon name="volume_up" :size="14" />
          </button>
          <button aria-label="复制" @click="copy">
            <UiIcon name="content_copy" :size="14" />
          </button>
          <button aria-label="重新生成" @click="emit('regenerate')">
            <UiIcon name="refresh" :size="14" />
          </button>
        </div>
        <time class="time">{{ time }}</time>
      </footer>
    </div>
  </div>
</template>

<style scoped>
.ai-msg {
  display: flex;
  justify-content: flex-start;
  width: 100%;
  gap: var(--space-3);
  animation: fadeInUp var(--dur-slow) var(--ease-out);
}
.avatar {
  flex: none;
  width: 32px;
  height: 32px;
  border-radius: var(--radius-full);
  display: grid;
  place-items: center;
  color: #FFFFFF;
  font-weight: 600;
  font-size: 14px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2);
}
.bubble {
  flex: 1;
  min-width: 0;
  max-width: 85%;
  padding: var(--space-4);
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  border-top-left-radius: 4px;
  box-shadow: var(--shadow-card);
}
.msg-head {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  margin-bottom: var(--space-2);
  flex-wrap: wrap;
}
.msg-head strong { font-size: var(--fs-body); font-weight: 600; color: var(--text-primary); }
.tag {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  font-size: var(--fs-body-sm);
  font-weight: 500;
  padding: 2px 8px;
  border-radius: var(--radius-sm);
}
.tag-quick { background: var(--color-quick-bg); color: var(--color-quick); }
.tag-deep { background: var(--color-deep-bg); color: var(--color-deep); }
.tag-live {
  background: rgba(99, 102, 241, 0.12);
  color: var(--brand-primary);
}
.live-dot {
  display: inline-block;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--brand-primary);
  animation: pulse-dot 1.2s ease-in-out infinite;
}
@keyframes pulse-dot {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.4; transform: scale(0.7); }
}
.skeleton {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  padding-top: var(--space-2);
}
.line {
  height: 12px;
  background: var(--bg-hover);
  border-radius: var(--radius-full);
  animation: pulse 1.5s ease-in-out infinite;
}
.stop-btn {
  align-self: flex-start;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  margin-top: var(--space-3);
  padding: 6px var(--space-3);
  background: var(--bg-hover);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  font-size: var(--fs-body-sm);
  transition: background var(--dur-fast), color var(--dur-fast);
}
.stop-btn:hover { background: var(--bg-selected); color: var(--text-primary); }

/* --- 打字机容器 --- */
.msg-text-wrap {
  position: relative;
  display: block;
  /* 让 Markdown 段落/列表的换行能正常展开 */
  word-break: break-word;
}

/* --- 闪烁光标（核心） --- */
.typing-cursor {
  display: inline-block;
  width: 2px;
  height: 1.1em;
  background: var(--brand-primary);
  vertical-align: text-bottom;
  margin-left: 2px;
  border-radius: 1px;
  animation: cursor-blink 1s step-end infinite;
  box-shadow: 0 0 8px rgba(99, 102, 241, 0.5);
}
@keyframes cursor-blink {
  0%, 50% { opacity: 1; }
  51%, 100% { opacity: 0; }
}

.msg-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: var(--space-3);
  padding-top: var(--space-3);
  border-top: 1px solid var(--border-base);
}
.actions { display: flex; gap: var(--space-1); }
.actions button {
  width: 28px;
  height: 28px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-full);
  color: var(--text-secondary);
  transition: background var(--dur-fast), color var(--dur-fast);
}
.actions button:hover { background: var(--bg-hover); color: var(--text-primary); }
.actions button.active { color: var(--brand-primary); background: var(--bg-brand-soft); }
.time { font-size: var(--fs-body-sm); color: var(--text-disabled); }

@media (max-width: 768px) {
  .bubble { max-width: 95%; }
  .actions button:nth-child(n+4) { display: none; }
}
</style>
