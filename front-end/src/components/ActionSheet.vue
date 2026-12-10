<script setup lang="ts">
import { onMounted, onUnmounted } from 'vue'
import UiIcon from './UiIcon.vue'

const props = defineProps<{
  open: boolean
  title?: string
  options: { label: string; icon?: string; danger?: boolean; onClick: () => void }[]
}>()
const emit = defineEmits<{ close: [] }>()

function onKey(e: KeyboardEvent): void {
  if (props.open && e.key === 'Escape') emit('close')
}

onMounted(() => document.addEventListener('keydown', onKey))
onUnmounted(() => document.removeEventListener('keydown', onKey))
</script>

<template>
  <transition name="sheet">
    <div v-if="open" class="sheet-mask" @click="emit('close')">
      <div class="sheet" @click.stop>
        <div v-if="title" class="title">{{ title }}</div>
        <button
          v-for="(o, i) in options"
          :key="i"
          class="option"
          :class="{ danger: o.danger }"
          @click="() => { o.onClick(); emit('close') }"
        >
          <UiIcon v-if="o.icon" :name="o.icon" :size="20" />
          <span>{{ o.label }}</span>
        </button>
        <div class="divider"></div>
        <button class="option cancel" @click="emit('close')">取消</button>
      </div>
    </div>
  </transition>
</template>

<style scoped>
.sheet-mask {
  position: fixed;
  inset: 0;
  z-index: var(--z-modal);
  display: flex;
  align-items: flex-end;
  justify-content: center;
  background: var(--bg-overlay);
}

.sheet {
  width: 100%;
  max-width: 480px;
  background: var(--bg-card);
  border-top-left-radius: var(--radius-xl);
  border-top-right-radius: var(--radius-xl);
  padding: var(--space-4);
  padding-bottom: calc(var(--space-4) + env(safe-area-inset-bottom));
  display: flex;
  flex-direction: column;
  gap: 0;
}

.title {
  text-align: center;
  font-size: var(--fs-body-sm);
  color: var(--text-secondary);
  padding: var(--space-2) 0 var(--space-4);
}

.option {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  width: 100%;
  padding: var(--space-4);
  font-size: var(--fs-body);
  color: var(--text-primary);
  border-bottom: 1px solid var(--border-base);
  text-align: left;
  transition: background var(--dur-fast);
}

.option:active {
  background: var(--bg-hover);
}

.option.danger {
  color: var(--text-error);
}

.option.cancel {
  color: var(--text-error);
  font-weight: 600;
  justify-content: center;
  border-bottom: 0;
  margin-top: var(--space-2);
  border-radius: var(--radius-md);
  background: var(--bg-page);
}

.divider {
  height: var(--space-2);
}

.sheet-enter-active,
.sheet-leave-active {
  transition: opacity var(--dur-base) var(--ease-out);
}
.sheet-enter-active .sheet,
.sheet-leave-active .sheet {
  transition: transform var(--dur-slow) var(--ease-out);
}
.sheet-enter-from,
.sheet-leave-to {
  opacity: 0;
}
.sheet-enter-from .sheet,
.sheet-leave-to .sheet {
  transform: translateY(100%);
}
</style>
