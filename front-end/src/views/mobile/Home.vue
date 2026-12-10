<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import UiIcon from '../../components/UiIcon.vue'
import { useUiStore } from '../../stores/ui'

const router = useRouter()
const ui = useUiStore()

interface Capability {
  name: string
  icon: string
  color: string
  to: { name: string }
}

const caps: Capability[] = [
  { name: '智能对话', icon: 'forum', color: '#6366F1', to: { name: 'm-chat' } },
  { name: '文档问答', icon: 'description', color: '#22C55E', to: { name: 'm-docs' } },
  { name: 'AI 绘画', icon: 'image', color: '#8B5CF6', to: { name: 'image-painting' } },
  { name: '联网搜索', icon: 'public', color: '#F59E0B', to: { name: 'search' } },
]

const questions = [
  '帮我写一份本周工作周报',
  '解释一下 Vue3 组合式 API',
  '推荐三本关于 AI 的入门书',
  '把这段话翻译成英文',
]

const text = ref('')
const showAttach = ref(false)

async function send(): Promise<void> {
  const v = text.value.trim()
  if (!v) return
  text.value = ''
  await router.push({ name: 'm-chat', query: { q: v } })
}

function ask(q: string): void {
  text.value = q
  void send()
}

function go(c: Capability): void {
  void router.push(c.to)
}
</script>

<template>
  <div class="home">
    <section class="hero">
      <h1>你好，今天想做什么？</h1>
      <p>选择一个能力，或直接输入问题</p>
    </section>

    <section class="grid" aria-label="能力入口">
      <button
        v-for="c in caps"
        :key="c.name"
        class="cap"
        :aria-label="c.name"
        @click="go(c)"
      >
        <div class="cap-icon" :style="{ color: c.color, background: c.color + '20' }">
          <UiIcon :name="c.icon" :size="28" />
        </div>
        <span class="cap-name">{{ c.name }}</span>
      </button>
    </section>

    <section class="examples">
      <h3>试试这些问题</h3>
      <button
        v-for="q in questions"
        :key="q"
        class="q-item"
        @click="ask(q)"
      >
        <span class="q-text">{{ q }}</span>
        <UiIcon name="arrow_forward" :size="16" />
      </button>
    </section>

    <div class="composer-wrap">
      <button v-if="showAttach" class="attach-btn" aria-label="图片">
        <UiIcon name="image" :size="20" />
      </button>
      <button class="attach-btn" aria-label="附件" @click="showAttach = !showAttach">
        <UiIcon name="attach_file" :size="20" />
      </button>
      <input
        v-model="text"
        type="text"
        class="input"
        placeholder="输入消息..."
        @keydown.enter="send"
      />
      <button class="mic-btn" aria-label="语音" @click="ui.pushToast('请长按开始录音', 'info')">
        <UiIcon name="mic" :size="20" />
      </button>
      <button
        class="send-btn"
        :class="{ active: text.trim().length > 0 }"
        :disabled="!text.trim()"
        aria-label="发送"
        @click="send"
      >
        <UiIcon name="arrow_upward" :size="18" />
      </button>
    </div>
  </div>
</template>

<style scoped>
.home {
  padding: var(--space-4) 0;
}

.hero {
  padding: var(--space-4) 24px var(--space-3);
}

.hero h1 {
  font-size: 22px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  letter-spacing: -0.01em;
}

.hero p {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 4px 0 0;
}

.grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--space-4);
  padding: var(--space-3) 24px;
}

.cap {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 120px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-xl);
  transition: background 200ms, border-color 200ms, transform 150ms;
}

.cap:active {
  transform: scale(0.97);
}

.cap-icon {
  width: 48px;
  height: 48px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-md);
  margin-bottom: 8px;
}

.cap-name {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
}

.examples {
  padding: var(--space-4) 24px 0;
}

.examples h3 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-secondary);
  margin: 0 0 var(--space-2);
}

.q-item {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 16px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-left: 3px solid transparent;
  border-radius: var(--radius-lg);
  color: var(--text-primary);
  font-size: 13px;
  text-align: left;
  margin-bottom: 10px;
  transition: background 200ms, border-color 200ms;
}

.q-item:hover {
  background: var(--bg-hover);
  border-left-color: var(--brand-primary);
}

.q-text {
  flex: 1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  margin-right: 8px;
}

.composer-wrap {
  position: fixed;
  bottom: 64px;
  left: 50%;
  transform: translateX(-50%);
  width: 100%;
  max-width: 428px;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background: var(--bg-page);
  border-top: 1px solid var(--border-base);
  z-index: var(--z-base);
}

.attach-btn, .mic-btn {
  width: 32px;
  height: 32px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-full);
  color: var(--text-secondary);
  flex: none;
  transition: background 150ms, color 150ms;
}

.attach-btn:hover, .mic-btn:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.input {
  flex: 1;
  height: 48px;
  padding: 0 12px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-xl);
  color: var(--text-primary);
  font-size: 14px;
  outline: 0;
  transition: border-color 200ms;
}

.input:focus {
  border-color: var(--brand-primary);
}

.input::placeholder {
  color: var(--text-disabled);
}

.send-btn {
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

.send-btn.active {
  background: var(--brand-gradient);
  color: #fff;
}

.send-btn.active:active {
  transform: scale(0.9);
}
</style>
