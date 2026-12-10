<script setup lang="ts">
import { useUiStore, type Toast } from '../stores/ui'

const ui = useUiStore()

const ICONS: Record<Toast['kind'], string> = {
  info: 'info',
  success: 'check_circle',
  warning: 'warning',
  error: 'error',
}
</script>

<template>
  <div class="toast-stack" aria-live="polite" aria-atomic="true">
    <transition-group name="toast">
      <div
        v-for="t in ui.toasts"
        :key="t.id"
        class="toast"
        :class="`toast-${t.kind}`"
        role="status"
      >
        <span class="material-symbols-outlined">{{ ICONS[t.kind] }}</span>
        <span class="toast-msg">{{ t.message }}</span>
        <button class="toast-close" aria-label="关闭通知" @click="ui.removeToast(t.id)">
          <span class="material-symbols-outlined">close</span>
        </button>
      </div>
    </transition-group>
  </div>
</template>

<style scoped>
.toast-stack {
  position: fixed;
  top: calc(var(--header-height) + var(--space-4));
  left: 50%;
  transform: translateX(-50%);
  z-index: var(--z-toast);
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  pointer-events: none;
}

.toast {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  min-width: 280px;
  max-width: 480px;
  padding: var(--space-3) var(--space-4);
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-modal);
  color: var(--text-primary);
  font-size: var(--fs-body);
  pointer-events: auto;
}

.toast .material-symbols-outlined:first-child {
  flex: none;
  font-size: 20px;
}

.toast-msg {
  flex: 1;
  min-width: 0;
  word-break: break-word;
}

.toast-close {
  flex: none;
  display: grid;
  place-items: center;
  width: 24px;
  height: 24px;
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  transition: background var(--dur-fast), color var(--dur-fast);
}

.toast-close:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.toast-close .material-symbols-outlined {
  font-size: 18px;
}

.toast-info { border-left: 3px solid var(--brand-primary); }
.toast-info .material-symbols-outlined:first-child { color: var(--brand-primary); }

.toast-success { border-left: 3px solid var(--text-success); }
.toast-success .material-symbols-outlined:first-child { color: var(--text-success); }

.toast-warning { border-left: 3px solid var(--text-warning); }
.toast-warning .material-symbols-outlined:first-child { color: var(--text-warning); }

.toast-error { border-left: 3px solid var(--text-error); }
.toast-error .material-symbols-outlined:first-child { color: var(--text-error); }

.toast-enter-active,
.toast-leave-active {
  transition: opacity var(--dur-base) var(--ease-out),
    transform var(--dur-base) var(--ease-out);
}

.toast-enter-from {
  opacity: 0;
  transform: translateY(-20px);
}

.toast-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}
</style>
