<script setup lang="ts">
import { ref, computed, onUnmounted } from 'vue'
import UiIcon from './UiIcon.vue'

const props = withDefaults(defineProps<{
  duration?: number
  variant?: 'user' | 'ai'
  showSpeed?: boolean
}>(), {
  duration: 32,
  variant: 'user',
  showSpeed: false,
})

const playing = ref(false)
const progress = ref(0)
const speed = ref<'0.5' | '1' | '1.5' | '2'>('1')
const speedOptions = ['0.5', '1', '1.5', '2'] as const
let timer: number | null = null

const time = computed(() => {
  const total = Math.floor(progress.value * props.duration)
  const m = Math.floor(total / 60)
  const s = total % 60
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
})

const total = computed(() => {
  const m = Math.floor(props.duration / 60)
  const s = props.duration % 60
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
})

function toggle(): void {
  if (playing.value) {
    pause()
  } else {
    play()
  }
}

function play(): void {
  playing.value = true
  const step = 0.1 * Number(speed.value)
  timer = window.setInterval(() => {
    progress.value = Math.min(1, progress.value + step / 10)
    if (progress.value >= 1) pause()
  }, 100)
}

function pause(): void {
  playing.value = false
  if (timer) {
    clearInterval(timer)
    timer = null
  }
}

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<template>
  <div class="voice-bar" :class="variant">
    <button class="play" :aria-label="playing ? '暂停' : '播放'" @click="toggle">
      <span class="material-symbols-outlined">{{ playing ? 'pause' : 'play_arrow' }}</span>
    </button>
    <div class="progress">
      <div class="bar" :style="{ width: progress * 100 + '%' }"></div>
    </div>
    <span class="time">{{ time }} / {{ total }}</span>
    <div v-if="showSpeed" class="speed">
      <span>{{ speed }}x</span>
    </div>
  </div>
</template>

<style scoped>
.voice-bar {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: 48px;
  padding: 0 var(--space-4);
  border-radius: var(--radius-2xl);
  min-width: 240px;
}

.voice-bar.user {
  background: rgba(255, 255, 255, 0.1);
  color: #FFFFFF;
}

.voice-bar.ai {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.play {
  width: 32px;
  height: 32px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-full);
  flex: none;
  transition: background var(--dur-fast);
}

.user .play {
  background: #FFFFFF;
  color: var(--brand-primary);
}

.ai .play {
  background: var(--brand-gradient);
  color: #FFFFFF;
}

.play:hover {
  opacity: 0.9;
}

.play :deep(.material-symbols-outlined) {
  font-size: 18px;
}

.progress {
  flex: 1;
  height: 4px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: var(--radius-full);
  overflow: hidden;
}

.ai .progress {
  background: var(--bg-selected);
}

.bar {
  height: 100%;
  border-radius: var(--radius-full);
  transition: width 100ms linear;
}

.user .bar {
  background: #FFFFFF;
}

.ai .bar {
  background: var(--brand-gradient);
}

.time {
  font-family: var(--font-mono);
  font-size: var(--fs-body-sm);
  flex: none;
}

.speed {
  flex: none;
  font-size: var(--fs-body-sm);
  color: var(--text-link);
  cursor: pointer;
}
</style>
