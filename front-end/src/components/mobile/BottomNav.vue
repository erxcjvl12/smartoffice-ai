<script setup lang="ts">
import { useRoute, useRouter } from 'vue-router'
import UiIcon from '../UiIcon.vue'

const route = useRoute()
const router = useRouter()

interface Tab {
  label: string
  icon: string
  match: (name: unknown) => boolean
  to: { name: string }
}

const tabs: Tab[] = [
  { label: '对话', icon: 'forum', match: n => n === 'm-home' || n === 'm-chat' || n === 'chat' || n === 'chat-empty', to: { name: 'm-chat' } },
  { label: '文档', icon: 'description', match: n => n === 'm-docs' || n === 'document-library' || n === 'document-detail' || n === 'document-qa' || n === 'document-upload', to: { name: 'm-docs' } },
  { label: '图片', icon: 'image', match: n => n === 'image-painting' || n === 'image-gallery', to: { name: 'image-painting' } },
  { label: '设置', icon: 'settings', match: n => typeof n === 'string' && n.startsWith('settings-'), to: { name: 'settings-profile' } },
]

function isActive(t: Tab): boolean {
  return t.match(route.name)
}

function go(t: Tab): void {
  router.push(t.to)
}
</script>

<template>
  <nav class="bottom-nav" aria-label="主导航">
    <button
      v-for="t in tabs"
      :key="t.label"
      class="nav-item"
      :class="{ active: isActive(t) }"
      :aria-label="t.label"
      @click="go(t)"
    >
      <UiIcon :name="t.icon" :size="24" />
      <span>{{ t.label }}</span>
    </button>
  </nav>
</template>

<style scoped>
.bottom-nav {
  position: fixed;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 100%;
  max-width: 428px;
  height: 64px;
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  background: var(--bg-page);
  border-top: 1px solid var(--border-base);
  z-index: var(--z-sticky);
  padding-bottom: env(safe-area-inset-bottom, 0);
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4px;
  color: var(--text-secondary);
  transition: color 150ms, transform 100ms;
}

.nav-item :deep(.material-symbols-outlined) {
  font-size: 24px;
}

.nav-item span {
  font-size: 10px;
}

.nav-item:active {
  transform: scale(0.9);
}

.nav-item.active {
  color: var(--brand-primary);
}
</style>
