<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { useChatStore } from '../../stores/chat'
import { useUiStore } from '../../stores/ui'
import UiIcon from '../../components/UiIcon.vue'

const router = useRouter()
const chat = useChatStore()
const ui = useUiStore()

const recording = ref(true)
const elapsed = ref(0)
const waveform = ref<number[]>(Array.from({ length: 24 }, () => Math.random() * 40 + 8))
const sliding = ref(false)
let timer: number | null = null
let waveTimer: number | null = null

const timeText = computed(() => {
  const s = Math.floor(elapsed.value / 10)
  const m = Math.floor(s / 60)
  const ss = String(s % 60).padStart(2, '0')
  return `00:${String(m).padStart(2, '0')}:${ss}`.slice(-8).replace(/^00:/, '')
})

onMounted(() => {
  timer = window.setInterval(() => {
    if (recording.value) elapsed.value++
  }, 100)
  waveTimer = window.setInterval(() => {
    waveform.value = waveform.value.map(() => Math.random() * 40 + 8)
  }, 120)
})

onBeforeUnmount(() => {
  if (timer) clearInterval(timer)
  if (waveTimer) clearInterval(waveTimer)
})

function cancel(): void {
  recording.value = false
  ui.pushToast('已取消录音', 'info')
  router.back()
}

async function send(): Promise<void> {
  recording.value = false
  // mock 转写
  const transcribed = '帮我整理一下今天的会议纪要，并列出待办事项。'
  if (!chat.currentSession) chat.createSession('语音对话')
  await chat.streamReply(transcribed)
  ui.pushToast('已发送语音消息', 'success')
  router.push({ name: 'chat' })
}

function onTouchStart(): void {
  sliding.value = true
}
function onTouchEnd(): void {
  sliding.value = false
}
</script>

<template>
  <div class="voice-overlay" @click.self="cancel">
    <div class="voice-card" role="dialog" aria-labelledby="voice-title">
      <h2 id="voice-title" class="sr-only">语音输入</h2>

      <div class="mic-wrap" :class="{ recording, slide: sliding }" @touchstart.passive="onTouchStart" @touchend.passive="onTouchEnd">
        <div class="mic-pulse"></div>
        <div class="mic-pulse delay"></div>
        <div class="mic-btn">
          <UiIcon name="mic" :size="64" />
        </div>
      </div>

      <div class="waveform" aria-hidden="true">
        <span
          v-for="(h, i) in waveform"
          :key="i"
          class="bar"
          :style="{ height: h + 'px', animationDelay: (i * 30) + 'ms' }"
        ></span>
      </div>

      <div class="time">{{ timeText }}</div>

      <p class="hint">{{ sliding ? '松开取消' : '松开发送，上滑取消' }}</p>

      <div class="actions">
        <button class="btn btn-ghost" @click="cancel">取消</button>
        <button class="btn btn-primary" @click="send">发送录音</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

.voice-overlay {
  position: fixed;
  inset: 0;
  z-index: 2000;
  background: rgba(0, 0, 0, 0.7);
  display: grid;
  place-items: center;
  animation: fadeIn 200ms ease-out;
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
}

.voice-card {
  width: 360px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-3xl);
  padding: 48px 32px 32px;
  display: flex;
  flex-direction: column;
  align-items: center;
  box-shadow: 0 24px 64px rgba(0, 0, 0, 0.5);
  animation: scaleIn 300ms cubic-bezier(0.4, 0, 0.2, 1);
}

.mic-wrap {
  position: relative;
  width: 200px;
  height: 200px;
  display: grid;
  place-items: center;
  margin-bottom: 32px;
}

.mic-pulse {
  position: absolute;
  inset: 0;
  border-radius: 50%;
  background: rgba(239, 68, 68, 0.15);
  animation: pulseRing 1.5s ease-out infinite;
}

.mic-pulse.delay {
  animation-delay: 0.75s;
}

.mic-btn {
  position: relative;
  width: 120px;
  height: 120px;
  border-radius: 50%;
  background: linear-gradient(135deg, #EF4444 0%, #F87171 100%);
  display: grid;
  place-items: center;
  color: #FFFFFF;
  box-shadow: 0 8px 24px rgba(239, 68, 68, 0.4);
  animation: pulse 1.5s ease-in-out infinite;
}

.waveform {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 3px;
  height: 56px;
  width: 100%;
  margin-bottom: 16px;
}

.bar {
  width: 3px;
  background: linear-gradient(180deg, #EF4444 0%, #F87171 100%);
  border-radius: 2px;
  transition: height 120ms ease-out;
}

.time {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  font-variant-numeric: tabular-nums;
  margin-bottom: 8px;
  letter-spacing: 0.04em;
}

.hint {
  font-size: 12px;
  color: var(--text-secondary);
  margin: 0 0 24px;
  text-align: center;
}

.actions {
  display: flex;
  gap: 12px;
  width: 100%;
}

.btn {
  flex: 1;
  height: 44px;
  border-radius: var(--radius-lg);
  font-size: 14px;
  font-weight: 500;
  transition: all 200ms;
}

.btn-ghost {
  background: var(--bg-hover);
  color: var(--text-primary);
  border: 1px solid var(--border-base);
}

.btn-ghost:hover {
  background: var(--bg-selected);
}

.btn-primary {
  background: var(--brand-gradient);
  color: #FFFFFF;
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.35);
}

.btn-primary:hover {
  background: var(--brand-gradient-hover);
  transform: translateY(-1px);
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes scaleIn {
  from { opacity: 0; transform: scale(0.9); }
  to { opacity: 1; transform: scale(1); }
}

@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.05); }
}

@keyframes pulseRing {
  0% { transform: scale(0.8); opacity: 0.6; }
  100% { transform: scale(1.4); opacity: 0; }
}

@media (prefers-reduced-motion: reduce) {
  .mic-pulse,
  .mic-btn {
    animation: none;
  }
}
</style>
