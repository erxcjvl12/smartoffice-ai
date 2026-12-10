<script setup lang="ts">
import { onMounted, onUnmounted } from 'vue'
import UiIcon from './UiIcon.vue'

const props = defineProps<{
  open: boolean
  src: string
  alt?: string
}>()
const emit = defineEmits<{ close: [] }>()

function onKey(e: KeyboardEvent): void {
  if (props.open && e.key === 'Escape') emit('close')
}

onMounted(() => document.addEventListener('keydown', onKey))
onUnmounted(() => document.removeEventListener('keydown', onKey))
</script>

<template>
  <transition name="lightbox">
    <div v-if="open" class="lightbox" role="dialog" aria-modal="true">
      <button class="close" aria-label="关闭" @click="emit('close')">
        <UiIcon name="close" :size="24" />
      </button>
      <div class="image-wrap" @click="emit('close')">
        <img :src="src" :alt="alt" />
      </div>
      <div class="toolbar" @click.stop>
        <button aria-label="下载">
          <UiIcon name="download" :size="20" />
          <span>下载</span>
        </button>
        <button aria-label="分享">
          <UiIcon name="share" :size="20" />
          <span>分享</span>
        </button>
        <button aria-label="删除" class="danger">
          <UiIcon name="delete" :size="20" />
          <span>删除</span>
        </button>
      </div>
    </div>
  </transition>
</template>

<style scoped>
.lightbox {
  position: fixed;
  inset: 0;
  z-index: var(--z-lightbox);
  background: rgba(0, 0, 0, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--space-4);
  animation: fadeIn var(--dur-base) var(--ease-out);
}

.close {
  position: absolute;
  top: var(--space-4);
  right: var(--space-4);
  width: 44px;
  height: 44px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-full);
  background: rgba(255, 255, 255, 0.1);
  color: #FFFFFF;
  transition: background var(--dur-fast);
}

.close:hover {
  background: rgba(255, 255, 255, 0.2);
}

.image-wrap {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: zoom-out;
  animation: scaleIn var(--dur-slow) var(--ease-out);
}

.image-wrap img {
  max-width: 90vw;
  max-height: 90vh;
  object-fit: contain;
  border-radius: var(--radius-md);
}

.toolbar {
  position: absolute;
  bottom: var(--space-6);
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  gap: var(--space-6);
  background: rgba(0, 0, 0, 0.6);
  padding: var(--space-3) var(--space-5);
  border-radius: var(--radius-full);
}

.toolbar button {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  color: #FFFFFF;
  font-size: var(--fs-body-sm);
  transition: opacity var(--dur-fast);
}

.toolbar button:hover {
  opacity: 0.8;
}

.toolbar button.danger {
  color: var(--text-error);
}

.lightbox-enter-active,
.lightbox-leave-active {
  transition: opacity var(--dur-base) var(--ease-out);
}
.lightbox-enter-from,
.lightbox-leave-to {
  opacity: 0;
}
</style>
