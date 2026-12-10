<script setup lang="ts">
import { ref, computed, nextTick, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useChatStore } from '../../stores/chat'
import { useModelStore } from '../../stores/model'
import { useUiStore } from '../../stores/ui'
import UiIcon from '../../components/UiIcon.vue'
import MessageBubbleUser from '../../components/MessageBubbleUser.vue'
import MessageBubbleAI from '../../components/MessageBubbleAI.vue'
import ActionSheet from '../../components/ActionSheet.vue'

const route = useRoute()
const router = useRouter()
const chat = useChatStore()
const model = useModelStore()
const ui = useUiStore()

const text = ref('')
const messagesEl = ref<HTMLElement | null>(null)
const showInfoSheet = ref(false)
const longPressMsgId = ref<string | null>(null)
const showActionSheet = ref(false)
const actionOptions = ref<{ label: string; icon?: string; danger?: boolean; onClick: () => void }[]>([])

const sessionTitle = '新对话'

function scrollToBottom(): void {
  void nextTick(() => {
    if (messagesEl.value) {
      messagesEl.value.scrollTop = messagesEl.value.scrollHeight
    }
  })
}

async function send(): Promise<void> {
  const v = text.value.trim()
  if (!v || chat.streaming) return
  if (!chat.currentSession) chat.createSession()
  text.value = ''
  await chat.streamReply(v)
}

function longPress(msgId: string, role: 'user' | 'assistant'): void {
  longPressMsgId.value = msgId
  if (role === 'user') {
    actionOptions.value = [
      { label: '复制', icon: 'content_copy', onClick: () => ui.pushToast('已复制', 'success') },
      {
        label: '删除',
        icon: 'delete',
        danger: true,
        onClick: () => {
          if (chat.currentSession && longPressMsgId.value) {
            const idx = chat.currentSession.messages.findIndex(m => m.id === longPressMsgId.value)
            if (idx >= 0) chat.currentSession.messages.splice(idx, 1)
            ui.pushToast('已删除消息', 'success')
          }
        },
      },
    ]
  } else {
    actionOptions.value = [
      { label: '复制', icon: 'content_copy', onClick: () => ui.pushToast('已复制', 'success') },
      { label: '重新生成', icon: 'refresh', onClick: () => ui.pushToast('正在重新生成…', 'info') },
      {
        label: '删除',
        icon: 'delete',
        danger: true,
        onClick: () => {
          if (chat.currentSession && longPressMsgId.value) {
            const idx = chat.currentSession.messages.findIndex(m => m.id === longPressMsgId.value)
            if (idx >= 0) chat.currentSession.messages.splice(idx, 1)
            ui.pushToast('已删除消息', 'success')
          }
        },
      },
    ]
  }
  showActionSheet.value = true
}

const infoOptions = computed(() => [
  { label: `模型：${model.current?.name || '未选择'}`, icon: 'memory', onClick: () => {} },
  { label: `模式：${chat.mode === 'quick' ? '快速' : '深度'}`, icon: 'bolt', onClick: () => {} },
  { label: 'Tokens：约 0', icon: 'token', onClick: () => {} },
])

function openInfo(): void {
  showInfoSheet.value = true
}

watch(
  () => chat.currentSession?.messages.length,
  () => scrollToBottom()
)

onMounted(() => {
  const q = route.query.q
  if (typeof q === 'string' && q.trim()) {
    if (!chat.currentSession) chat.createSession()
    void chat.streamReply(q)
  }
  scrollToBottom()
})
</script>

<template>
  <div class="mobile-chat">
    <header class="bar">
      <button class="back" aria-label="返回" @click="router.back()">
        <UiIcon name="arrow_back" :size="20" />
      </button>
      <button class="title-btn" @click="openInfo">
        <span class="title-text">{{ sessionTitle }}</span>
        <UiIcon name="expand_more" :size="16" />
      </button>
      <button class="web" :class="{ on: model.webSearch }" aria-label="联网搜索" @click="model.toggleSearch()">
        <UiIcon name="public" :size="18" />
      </button>
    </header>

    <div ref="messagesEl" class="messages" :class="{ 'is-empty': !chat.currentSession }">
      <div v-if="!chat.currentSession || chat.currentSession.messages.length === 0" class="empty">
        <div class="empty-logo">S</div>
        <h2>开始新对话</h2>
        <p>在下方输入问题，AI 会基于你的设置给出回复</p>
      </div>
      <div v-else class="messages-inner">
        <template v-for="m in chat.currentSession.messages" :key="m.id">
          <MessageBubbleUser
            v-if="m.role === 'user'"
            :message="m"
            @pointerdown="longPress(m.id, 'user')"
          />
          <MessageBubbleAI
            v-else
            :message="m"
            @stop="chat.stopStreaming()"
            @regenerate="ui.pushToast('正在重新生成', 'info')"
            @feedback="ui.pushToast('感谢反馈', 'success')"
            @speak="ui.pushToast('开始朗读', 'info')"
            @copy="ui.pushToast('已复制', 'success')"
            @pointerdown="longPress(m.id, 'assistant')"
          />
        </template>
      </div>
    </div>

    <div class="composer">
      <button class="cm-btn" aria-label="附件">
        <UiIcon name="attach_file" :size="20" />
      </button>
      <textarea
        v-model="text"
        class="cm-input"
        rows="1"
        placeholder="输入消息..."
        @keydown.enter.exact.prevent="send"
      ></textarea>
      <button class="cm-btn" aria-label="语音" @click="ui.pushToast('请长按开始录音', 'info')">
        <UiIcon name="mic" :size="20" />
      </button>
      <button
        class="cm-send"
        :class="{ active: text.trim().length > 0 && !chat.streaming, disabled: chat.streaming }"
        :disabled="!text.trim() && !chat.streaming"
        :aria-label="chat.streaming ? '停止' : '发送'"
        @click="chat.streaming ? chat.stopStreaming() : send()"
      >
        <UiIcon :name="chat.streaming ? 'stop' : 'arrow_upward'" :size="18" />
      </button>
    </div>

    <ActionSheet
      :open="showActionSheet"
      title="消息操作"
      :options="actionOptions"
      @close="showActionSheet = false"
    />

    <ActionSheet
      :open="showInfoSheet"
      title="会话信息"
      :options="infoOptions"
      @close="showInfoSheet = false"
    />
  </div>
</template>

<style scoped>
.mobile-chat {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 56px);
}

.bar {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: var(--bg-page);
  border-bottom: 1px solid var(--border-base);
}

.back, .web {
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  color: var(--text-secondary);
  flex: none;
}

.back:active, .web:active {
  background: var(--bg-hover);
}

.web.on {
  color: var(--color-search);
  background: var(--color-search-bg);
}

.title-btn {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  color: var(--text-primary);
  font-size: 14px;
  font-weight: 500;
}

.title-text {
  max-width: 200px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px 16px 120px;
}

.is-empty {
  display: flex;
  align-items: center;
  justify-content: center;
}

.empty {
  text-align: center;
  padding: 40px 20px;
}

.empty-logo {
  width: 64px;
  height: 64px;
  margin: 0 auto var(--space-3);
  background: var(--brand-gradient);
  border-radius: var(--radius-xl);
  display: grid;
  place-items: center;
  color: #fff;
  font-size: 28px;
  font-weight: 700;
}

.empty h2 {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 4px;
}

.empty p {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 0;
}

.messages-inner {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.composer {
  position: fixed;
  bottom: 64px;
  left: 50%;
  transform: translateX(-50%);
  width: 100%;
  max-width: 428px;
  display: flex;
  align-items: flex-end;
  gap: 6px;
  padding: 8px 12px;
  background: var(--bg-page);
  border-top: 1px solid var(--border-base);
  z-index: var(--z-base);
}

.cm-btn {
  width: 32px;
  height: 32px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  color: var(--text-secondary);
  flex: none;
}

.cm-btn:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.cm-input {
  flex: 1;
  min-height: 36px;
  max-height: 120px;
  padding: 8px 12px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-xl);
  color: var(--text-primary);
  font-size: 14px;
  font-family: inherit;
  resize: none;
  outline: 0;
}

.cm-input:focus {
  border-color: var(--brand-primary);
}

.cm-send {
  width: 32px;
  height: 32px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: var(--bg-selected);
  color: var(--text-disabled);
  flex: none;
  transition: background 200ms, color 200ms, transform 100ms;
}

.cm-send.active {
  background: var(--brand-gradient);
  color: #fff;
}

.cm-send.disabled {
  background: var(--color-quick);
  color: #fff;
}

.cm-send.active:active {
  transform: scale(0.9);
}
</style>
