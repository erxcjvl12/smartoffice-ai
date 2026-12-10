<script setup lang="ts">
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useModelStore } from '../stores/model'
import { useChatStore } from '../stores/chat'
import { useUiStore } from '../stores/ui'
import UiIcon from './UiIcon.vue'

const model = useModelStore()
const chat = useChatStore()
const ui = useUiStore()
const router = useRouter()
const route = useRoute()

function toggleMode(mode: 'quick' | 'deep'): void {
  if (chat.mode === mode) return
  chat.setMode(mode)
  ui.pushToast(mode === 'quick' ? '已切换至快速模式 ⚡' : '已切换至深度模式 🔍', 'info')
}

function toggleSearch(): void {
  model.toggleSearch()
  ui.pushToast(model.webSearch ? '已开启联网搜索 🌐' : '已关闭联网搜索', 'info')
}

/**
 * 头像点击：跳转至个人资料设置
 * 已处于个人资料页时点击不会重复跳转，避免无意义 history
 */
const isOnProfile = computed(() => route.name === 'settings-profile')

function goToProfile(): void {
  if (isOnProfile.value) return
  void router.push({ name: 'settings-profile' })
}
</script>

<template>
  <header class="header">
    <div class="left">
      <button class="menu-btn" aria-label="打开侧边栏" @click="ui.toggleSidebar">
        <UiIcon name="menu" :size="20" />
      </button>
      <div class="brand">
        <div class="brand-logo">
          <span>S</span>
        </div>
        <span class="brand-name">SmartOffice AI</span>
      </div>
    </div>

    <div class="center">
      <button
        class="mode-btn mode-quick"
        :class="{ active: chat.mode === 'quick' }"
        @click="toggleMode('quick')"
        :aria-pressed="chat.mode === 'quick'"
      >
        <UiIcon name="bolt" :size="14" />快速模式
      </button>
      <button
        class="mode-btn mode-deep"
        :class="{ active: chat.mode === 'deep' }"
        @click="toggleMode('deep')"
        :aria-pressed="chat.mode === 'deep'"
      >
        <UiIcon name="search" :size="14" />深度模式
      </button>

      <button
        class="search-toggle"
        :class="{ on: model.webSearch }"
        @click="toggleSearch"
        :aria-pressed="model.webSearch"
        :title="model.webSearch ? '关闭联网搜索' : '开启联网搜索'"
      >
        <UiIcon name="public" :size="14" />
        <span>联网搜索</span>
      </button>
    </div>

    <div class="right">
      <button class="icon-btn" aria-label="通知">
        <UiIcon name="notifications" :size="20" />
        <span class="badge"></span>
      </button>
      <button
        class="avatar-btn"
        :class="{ active: isOnProfile }"
        :aria-label="isOnProfile ? '当前页：个人资料' : '前往个人资料设置'"
        :title="isOnProfile ? '当前在个人资料页' : '点击前往个人资料设置'"
        :aria-current="isOnProfile ? 'page' : undefined"
        @click="goToProfile"
      >
        <img
          src="https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=professional%20asian%20male%20portrait%20photo%20soft%20light%20dark%20background&image_size=square"
          alt="用户头像"
        />
      </button>
    </div>
  </header>
</template>

<style scoped>
.header {
  position: fixed;
  top: 0;
  left: var(--sidebar-width);
  right: 0;
  height: var(--header-height);
  z-index: var(--z-header);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 var(--space-4);
  background: var(--bg-page);
  border-bottom: 1px solid var(--border-base);
  transition: left var(--dur-mid) var(--ease-in-out);
}

.left,
.right,
.center {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.menu-btn {
  display: none;
  width: 36px;
  height: 36px;
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  align-items: center;
  justify-content: center;
}

.menu-btn:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.brand {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.brand-logo {
  width: 32px;
  height: 32px;
  border-radius: var(--radius-lg);
  background: var(--brand-gradient);
  display: grid;
  place-items: center;
  color: #FFFFFF;
  font-weight: 700;
  font-size: 18px;
  box-shadow: 0 2px 6px rgba(99, 102, 241, 0.3);
}

.brand-name {
  font-size: var(--fs-brand-title);
  font-weight: var(--fw-brand-title);
  letter-spacing: var(--ls-brand-title);
  color: var(--text-primary);
}

.center {
  gap: var(--space-2);
  flex: 1;
  justify-content: center;
  max-width: 720px;
  margin: 0 auto;
}

.mode-btn {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  height: 32px;
  padding: 0 12px;
  border-radius: var(--radius-full);
  font-size: var(--fs-body-sm);
  font-weight: 500;
  transition: background var(--dur-base) var(--ease-in-out), color var(--dur-base) var(--ease-in-out);
}

.mode-quick {
  background: var(--color-quick-bg);
  border: 1px solid var(--color-quick-border);
  color: var(--color-quick);
}
.mode-quick:hover { background: rgba(245, 158, 11, 0.2); }
.mode-quick.active { background: var(--color-quick); color: #FFFFFF; border-color: var(--color-quick); }

.mode-deep {
  background: var(--color-deep-bg);
  border: 1px solid var(--color-deep-border);
  color: var(--color-deep);
}
.mode-deep:hover { background: rgba(59, 130, 246, 0.2); }
.mode-deep.active { background: var(--color-deep); color: #FFFFFF; border-color: var(--color-deep); }

.search-toggle {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  height: 32px;
  padding: 0 12px;
  border-radius: var(--radius-full);
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  color: var(--text-secondary);
  font-size: var(--fs-body-sm);
  font-weight: 500;
  transition: background var(--dur-base) var(--ease-in-out), color var(--dur-base) var(--ease-in-out), border-color var(--dur-base) var(--ease-in-out);
}

.search-toggle.on {
  background: var(--color-search-bg);
  border-color: var(--color-search-border);
  color: var(--color-search);
}

.icon-btn {
  position: relative;
  width: 36px;
  height: 36px;
  border-radius: var(--radius-md);
  display: grid;
  place-items: center;
  color: var(--text-secondary);
  transition: background var(--dur-fast), color var(--dur-fast);
}

.icon-btn:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.icon-btn .badge {
  position: absolute;
  top: 6px;
  right: 6px;
  width: 8px;
  height: 8px;
  border-radius: var(--radius-full);
  background: var(--text-error);
  border: 2px solid var(--bg-page);
}

.avatar-btn {
  width: 32px;
  height: 32px;
  border-radius: var(--radius-full);
  overflow: hidden;
  border: 2px solid var(--border-base);
  padding: 0;
  cursor: pointer;
  transition: border-color var(--dur-fast),
    box-shadow var(--dur-fast),
    transform var(--dur-fast);
}

.avatar-btn:hover {
  border-color: var(--brand-primary);
  box-shadow: 0 0 0 3px var(--bg-brand-soft);
}

.avatar-btn:focus-visible {
  outline: none;
  border-color: var(--brand-primary);
  box-shadow: 0 0 0 3px var(--bg-brand-soft);
}

.avatar-btn:active {
  transform: scale(0.92);
}

/* 当前正处于个人资料页：常驻高亮，明确反馈 */
.avatar-btn.active {
  border-color: var(--brand-primary);
  box-shadow: 0 0 0 2px var(--bg-brand-soft);
}

.avatar-btn img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
  transition: transform var(--dur-fast);
}

.avatar-btn:hover img {
  transform: scale(1.06);
}

/* 浅色主题适配 */
:global(.theme-light) .header { background: var(--bg-page); }
:global(.theme-light) .icon-btn .badge { border-color: var(--bg-page); }

/* 响应式 */
@media (max-width: 1100px) {
  .brand-name { display: none; }
  .center { gap: var(--space-1); }
  .mode-btn span,
  .search-toggle span { display: none; }
}

@media (max-width: 900px) {
  .header { left: 0; }
  .menu-btn { display: grid; }
}

@media (max-width: 768px) {
  .center { display: none; }
}
</style>
