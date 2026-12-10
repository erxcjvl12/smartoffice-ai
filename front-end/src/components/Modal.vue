<script setup lang="ts">
import { onMounted, onUnmounted, watch } from 'vue'
import UiIcon from './UiIcon.vue'

const props = defineProps<{
  open: boolean
  title?: string
  width?: string
  closeOnBackdrop?: boolean
}>()
const emit = defineEmits<{ close: [] }>()

function onKey(e: KeyboardEvent): void {
  if (props.open && e.key === 'Escape') emit('close')
}

onMounted(() => document.addEventListener('keydown', onKey))
onUnmounted(() => document.removeEventListener('keydown', onKey))

watch(() => props.open, v => {
  if (v) document.body.classList.add('no-scroll')
  else document.body.classList.remove('no-scroll')
})
</script>

<template>
  <transition name="modal">
    <div v-if="open" class="modal-mask" role="dialog" aria-modal="true">
      <div class="backdrop" @click="closeOnBackdrop !== false && emit('close')"></div>
      <div class="modal" :style="{ maxWidth: width || '560px' }">
        <header v-if="title || $slots.header" class="modal-head">
          <slot name="header">
            <h3>{{ title }}</h3>
          </slot>
          <button class="close" aria-label="关闭" @click="emit('close')">
            <UiIcon name="close" :size="18" />
          </button>
        </header>
        <div class="modal-body">
          <slot />
        </div>
        <footer v-if="$slots.footer" class="modal-foot">
          <slot name="footer" />
        </footer>
      </div>
    </div>
  </transition>
</template>

<style scoped>
.modal-mask {
  position: fixed;
  inset: 0;
  z-index: var(--z-modal);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--space-4);
}

.backdrop {
  position: absolute;
  inset: 0;
  background: var(--bg-overlay);
  backdrop-filter: blur(2px);
}

.modal {
  position: relative;
  width: 100%;
  max-height: 90vh;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-modal);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.modal-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-4) var(--space-5);
  border-bottom: 1px solid var(--border-base);
}

.modal-head h3 {
  font-size: var(--fs-module-title);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.close {
  width: 32px;
  height: 32px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  transition: background var(--dur-fast), color var(--dur-fast);
}

.close:hover {
  background: var(--bg-hover);
  color: var(--text-error);
}

.modal-body {
  flex: 1;
  padding: var(--space-5);
  overflow-y: auto;
}

.modal-foot {
  display: flex;
  justify-content: flex-end;
  gap: var(--space-3);
  padding: var(--space-4) var(--space-5);
  border-top: 1px solid var(--border-base);
}

.modal-enter-active,
.modal-leave-active {
  transition: opacity var(--dur-base) var(--ease-out);
}
.modal-enter-active .modal,
.modal-leave-active .modal {
  transition: transform var(--dur-base) var(--ease-out), opacity var(--dur-base) var(--ease-out);
}
.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}
.modal-enter-from .modal,
.modal-leave-to .modal {
  opacity: 0;
  transform: scale(0.95);
}
</style>
