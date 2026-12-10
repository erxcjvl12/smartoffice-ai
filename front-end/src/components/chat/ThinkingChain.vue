<script setup lang="ts">
const props = defineProps<{
  content: string
  open: boolean
}>()
const emit = defineEmits<{ 'update:open': [v: boolean] }>()

function toggle(): void {
  emit('update:open', !props.open)
}
</script>

<template>
  <div class="thinking-chain" :class="{ open }">
    <button class="header" @click="toggle" :aria-expanded="open">
      <span class="label">
        <span class="material-symbols-outlined">psychology</span>
        <span>思维链{{ open ? '' : '（已折叠）' }}</span>
      </span>
      <span class="toggle">{{ open ? '收起 ▲' : '展开 ▼' }}</span>
    </button>
    <transition name="expand">
      <div v-if="open" class="body">
        <pre>{{ content }}</pre>
      </div>
    </transition>
  </div>
</template>

<style scoped>
.thinking-chain {
  background: var(--bg-hover);
  border-radius: var(--radius-lg);
  padding: 10px var(--space-4);
  margin-bottom: var(--space-3);
  transition: border var(--dur-base);
}

.thinking-chain.open {
  border: 1px solid var(--border-base);
  padding: var(--space-4);
}

.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  cursor: pointer;
  font-size: var(--fs-body-sm);
  color: var(--text-secondary);
  user-select: none;
}

.label {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  color: var(--color-think);
  font-weight: 600;
}

.label :deep(.material-symbols-outlined) {
  font-size: 14px;
}

.toggle {
  color: var(--text-link);
  font-size: var(--fs-body-sm);
}

.body {
  margin-top: var(--space-3);
  font-family: var(--font-mono);
  font-size: var(--fs-code);
  color: var(--text-secondary);
  line-height: 1.8;
}

.body pre {
  margin: 0;
  white-space: pre-wrap;
  word-break: break-word;
}

.expand-enter-active,
.expand-leave-active {
  transition: opacity var(--dur-slow) var(--ease-out),
    max-height var(--dur-slow) var(--ease-out);
  overflow: hidden;
}
.expand-enter-from,
.expand-leave-to {
  opacity: 0;
  max-height: 0;
}
.expand-enter-to,
.expand-leave-from {
  opacity: 1;
  max-height: 400px;
}
</style>
