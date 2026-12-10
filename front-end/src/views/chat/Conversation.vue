<script setup lang="ts">
/**
 * Conversation.vue
 * --------------------------------------------------------------------
 * 聊天主视图。整合：
 *   1. 流式打字机（每条 AI 消息 <MessageBubbleAI> 内部 useTypewriter 实现）
 *   2. 智能自动滚动（useAutoScroll 集中处理容器滚动）
 *      - 仅在 AI 流式输出时自动滚动
 *      - 用户主动向上滚动时停止自动滚动
 *      - 用户回到底部时自动恢复
 *   3. 用户消息 / AI 气泡视觉差异（由各 bubble 组件控制）
 *   4. 流式结束状态：store 保留完整回答，bubble 结束逐字拼接
 */
import { computed, ref, watch, onMounted, nextTick } from 'vue'
import { useChatStore } from '../../stores/chat'
import { useModelStore } from '../../stores/model'
import { useUiStore } from '../../stores/ui'
import { useAutoScroll } from '../../composables/useAutoScroll'
import MessageBubbleAI from '../../components/MessageBubbleAI.vue'
import MessageBubbleUser from '../../components/MessageBubbleUser.vue'
import ChatComposer from '../../components/ChatComposer.vue'
import UiIcon from '../../components/UiIcon.vue'
import ChatEmpty from './Empty.vue'

const chat = useChatStore()
const model = useModelStore()
const ui = useUiStore()

const messagesEl = ref<HTMLDivElement | null>(null)
const messagesInnerEl = ref<HTMLDivElement | null>(null)

const messages = computed(() => chat.currentSession?.messages ?? [])
const showEmpty = computed(() => !chat.currentSession || messages.value.length === 0)
const currentMode = computed(() => chat.mode)
const isStreaming = computed(() => chat.streaming)

/** 最后一条 AI 消息的 content（用于监听"流式字符增长"） */
const lastAIContent = computed(() => {
  const list = messages.value
  for (let i = list.length - 1; i >= 0; i--) {
    if (list[i].role === 'assistant') return list[i].content
  }
  return ''
})

/**
 * 智能滚动 composable（增强版）
 *  - 用 ResizeObserver 监控 messages-inner 高度变化 → 立即跟随
 *  - @scroll 检测用户主动滚动 → 暂停自动滚动
 *  - RAF + 50ms 节流，避免抖动
 */
const scroll = useAutoScroll(messagesEl, messagesInnerEl, isStreaming)

function toggleMode(): void {
  const next = currentMode.value === 'quick' ? 'deep' : 'quick'
  chat.setMode(next)
  ui.pushToast(`已切换至${next === 'quick' ? '快速' : '深度'}模式`, 'success')
}

function toggleWebSearch(): void {
  model.webSearch = !model.webSearch
  ui.pushToast(model.webSearch ? '联网搜索已开启' : '联网搜索已关闭', 'info')
}

function stop(): void {
  chat.stopStreaming()
}

function regenerate(msgId: string): void {
  const list = messages.value
  const idx = list.findIndex(m => m.id === msgId)
  if (idx <= 0) return
  const session = chat.currentSession
  if (!session) return
  const userMsg = list[idx - 1]
  if (userMsg.role !== 'user') return
  session.messages.splice(idx, 1)
  // 重新触发后，新 AI 流式占位消息会尝试跟随到底部。
  void chat.streamReply(userMsg.content)
}

function feedback(msgId: string, value: 'up' | 'down'): void {
  const m = messages.value.find(x => x.id === msgId)
  if (m) m.feedback = value === m.feedback ? null : value
  ui.pushToast(value === 'up' ? '感谢你的反馈' : '已记录', 'success')
}

function speak(): void {
  ui.pushToast('开始语音播报', 'info')
}

function copy(): void {
  ui.pushToast('已复制', 'success')
}

/**
 * 监听：消息条数变化
 *   - 用户消息不会触发强制滚动
 *   - 仅当新加入的是 AI 流式占位消息时，才尝试跟随到底部
 */
watch(
  () => messages.value.length,
  () => {
    const newest = messages.value[messages.value.length - 1]
    if (newest?.role === 'assistant' && newest.status === 'streaming') {
      nextTick(() => scroll.onAiStreamStart())
    }
  }
)

/**
 * 监听：后端 chunk 到达 → 作为兜底（主跟随靠气泡 typed 事件）
 */
watch(lastAIContent, () => {
  scroll.onStreamChunk()
})

/**
 * 监听：流式结束
 *   → 再尝试跟随一次，仍尊重用户查看历史时的 pinned 状态
 */
watch(isStreaming, (now, before) => {
  if (before && !now) {
    nextTick(() => scroll.onStreamChunk())
  }
})

/** 滚回底部按钮（用户离开底部时显示） */
function scrollToBottomNow(): void {
  scroll.forceScrollToBottom()
}

onMounted(() => {
  nextTick(() => scroll.forceScrollToBottom())
})
</script>

<template>
  <div class="chat-page">
    <header class="mode-bar">
      <div class="left">
        <span class="mode-tag" :class="`tag-${currentMode}`">
          <UiIcon :name="currentMode === 'quick' ? 'bolt' : 'search'" :size="14" />
          {{ currentMode === 'quick' ? '快速模式' : '深度模式' }}
        </span>
        <button class="switch-btn" @click="toggleMode" aria-label="切换模式">
          <UiIcon name="swap_horiz" :size="14" />
          <span>切换为{{ currentMode === 'quick' ? '深度' : '快速' }}</span>
        </button>
        <button class="web-toggle" :class="{ on: model.webSearch }" @click="toggleWebSearch" aria-label="联网搜索">
          <UiIcon name="public" :size="14" />
          <span>联网{{ model.webSearch ? '已开' : '已关' }}</span>
        </button>
      </div>
    </header>

    <!--
      关键属性：
        - @scroll="scroll.onScroll"  → 用户滚动检测
        - flex: 1 + min-height: 0 + overflow-y: auto → 固定高度 + 超出滚动
    -->
    <div
      ref="messagesEl"
      class="messages"
      :class="{ 'is-empty': showEmpty, 'is-streaming': isStreaming, 'is-pinned': scroll.pinned.value }"
      @scroll="scroll.onScroll"
    >
      <ChatEmpty v-if="showEmpty" />
      <template v-else>
        <div ref="messagesInnerEl" class="messages-inner">
          <template v-for="m in messages" :key="m.id">
            <MessageBubbleUser v-if="m.role === 'user'" :message="m" />
            <MessageBubbleAI
              v-else-if="m.role === 'assistant'"
              :message="m"
              @stop="stop"
              @typed="scroll.onStreamChunk"
              @regenerate="regenerate(m.id)"
              @feedback="(v: 'up' | 'down') => feedback(m.id, v)"
              @speak="speak"
              @copy="copy"
            />
          </template>
        </div>
      </template>

      <!-- 用户离开底部时显示的"回到最新"按钮 -->
      <transition name="fade">
        <button
          v-if="scroll.pinned.value && messages.length > 0"
          class="scroll-to-bottom"
          aria-label="回到最新"
          @click="scrollToBottomNow"
        >
          <UiIcon name="arrow_downward" :size="16" />
          <span>{{ isStreaming ? '跟随最新' : '回到最新' }}</span>
          <span v-if="isStreaming" class="pulse-dot" aria-hidden="true"></span>
        </button>
      </transition>
    </div>

    <div class="composer-wrap">
      <ChatComposer />
    </div>
  </div>
</template>

<style scoped>
.chat-page {
  display: flex;
  flex-direction: column;
  flex: 1;
  /* 兜底：固定视口高度（防止外层 flex 撑不开导致内容超长） */
  min-height: 0;
  height: 100%;
  position: relative;
}
.mode-bar {
  display: flex;
  align-items: center;
  justify-content: flex-start;
  padding: 12px 24px;
  border-bottom: 1px solid var(--border-base);
  background: var(--bg-page);
  flex: none;
  position: relative;
  z-index: 5;
}
.mode-bar .left { display: flex; align-items: center; gap: 8px; }
.mode-tag {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  border-radius: var(--radius-full);
  font-size: 12px;
  font-weight: 500;
}
.tag-quick { background: rgba(245, 158, 11, 0.12); color: var(--color-quick); }
.tag-deep { background: rgba(59, 130, 246, 0.12); color: var(--color-deep); }
.switch-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-full);
  font-size: 12px;
  color: var(--text-secondary);
  transition: background 200ms, color 200ms, border-color 200ms;
}
.switch-btn:hover { background: var(--bg-hover); color: var(--text-primary); border-color: var(--brand-primary); }
.web-toggle {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-full);
  font-size: 12px;
  color: var(--text-secondary);
  transition: all 200ms;
}
.web-toggle:hover { border-color: rgba(16, 185, 129, 0.4); }
.web-toggle.on { background: rgba(16, 185, 129, 0.12); border-color: rgba(16, 185, 129, 0.4); color: var(--color-search); }

/* === 聊天容器：固定高度 + 纵向滚动条 === */
.messages {
  flex: 1 1 auto;
  min-height: 0;
  max-height: 100%;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 24px 24px 16px;
  display: flex;
  flex-direction: column;
  position: relative;
  scroll-behavior: smooth;
  -webkit-overflow-scrolling: touch;
}
.messages.is-empty { justify-content: flex-start; }
.messages-inner {
  display: flex;
  flex-direction: column;
  gap: 16px;
  max-width: 900px;
  width: 100%;
  margin: 0 auto;
  padding-bottom: 8px;
}
.composer-wrap {
  flex: none;
  padding: 0 24px 16px;
  background: var(--bg-page);
  border-top: 1px solid var(--border-base);
}

/* === "回到最新"按钮（pinned 状态） === */
.scroll-to-bottom {
  position: sticky;
  bottom: 12px;
  align-self: center;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  background: var(--brand-primary);
  color: #FFFFFF;
  border: none;
  border-radius: var(--radius-full);
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
  margin-top: -36px; /* 让按钮浮在内容之上 */
  z-index: 4;
  transition: transform 200ms, box-shadow 200ms;
}
.scroll-to-bottom:hover { transform: translateY(-2px); box-shadow: 0 6px 16px rgba(99, 102, 241, 0.5); }
.scroll-to-bottom:active { transform: translateY(0); }
.pulse-dot {
  display: inline-block;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #FFFFFF;
  animation: pulse-dot-anim 1.2s ease-in-out infinite;
}
@keyframes pulse-dot-anim {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.4; transform: scale(0.7); }
}
.fade-enter-active, .fade-leave-active { transition: opacity 200ms, transform 200ms; }
.fade-enter-from, .fade-leave-to { opacity: 0; transform: translateY(8px); }

/* === 流式中：容器加一个柔和的发光边框作为视觉提示 === */
.messages.is-streaming {
  box-shadow: inset 0 0 0 1px rgba(99, 102, 241, 0.08);
}

/* === 滚动条美化 === */
.messages::-webkit-scrollbar { width: 8px; }
.messages::-webkit-scrollbar-track { background: transparent; }
.messages::-webkit-scrollbar-thumb { background: var(--border-base); border-radius: 4px; }
.messages::-webkit-scrollbar-thumb:hover { background: var(--text-disabled); }
</style>
