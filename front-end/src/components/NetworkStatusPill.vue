<!--
  网络状态指示器
  - 显示后端健康状态、延迟
  - 点击手动重试
  - 集成 useNetworkStatus composable
-->
<script setup lang="ts">
import { computed } from 'vue'
import { useNetworkStatus } from '../composables/useNetworkStatus'

const { status, latencyMs, errorMessage, check } = useNetworkStatus()

const label = computed(() => {
  if (status.value === 'online')
    return `服务正常${latencyMs.value >= 0 ? ` · ${latencyMs.value}ms` : ''}`
  if (status.value === 'checking') return '检测中…'
  return '服务异常'
})

const tooltip = computed(() => {
  if (status.value === 'online')
    return `后端连接正常${latencyMs.value >= 0 ? `（${latencyMs.value}ms）` : ''}`
  if (status.value === 'checking') return '正在检测后端连接'
  return errorMessage.value || '后端服务不可达，点击重试'
})

async function onClick(): Promise<void> {
  await check(true)
}
</script>

<template>
  <button
    class="net-pill"
    :class="status"
    :title="tooltip"
    type="button"
    @click="onClick"
  >
    <span class="dot"></span>
    <span class="text">{{ label }}</span>
  </button>
</template>

<style scoped>
.net-pill {
  position: absolute;
  top: 16px;
  right: 16px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  background: var(--bg-hover, rgba(255, 255, 255, 0.05));
  border: 1px solid var(--border-base, rgba(255, 255, 255, 0.1));
  border-radius: 999px;
  font-size: 12px;
  color: var(--text-secondary, #9ca3af);
  cursor: pointer;
  transition: all 200ms ease;
  z-index: 10;
  font-family: inherit;
}

.net-pill:hover {
  background: rgba(255, 255, 255, 0.08);
  color: var(--text-primary, #f3f4f6);
}

.dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  transition: background 200ms ease;
  flex: none;
}

.net-pill.online .dot {
  background: #22c55e;
  box-shadow: 0 0 8px rgba(34, 197, 94, 0.6);
  animation: pulse 2s ease-in-out infinite;
}

.net-pill.offline .dot {
  background: #ef4444;
  box-shadow: 0 0 8px rgba(239, 68, 68, 0.6);
}

.net-pill.checking .dot {
  background: #f59e0b;
  animation: blink 1s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.6; }
}

@keyframes blink {
  0%, 100% { opacity: 0.3; }
  50% { opacity: 1; }
}
</style>
