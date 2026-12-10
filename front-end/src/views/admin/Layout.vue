<script setup lang="ts">
import { onMounted, onBeforeUnmount } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUiStore } from '../../stores/ui'
import UiIcon from '../../components/UiIcon.vue'

const route = useRoute()
const router = useRouter()
const ui = useUiStore()

onMounted(() => {
  document.documentElement.classList.add('theme-light')
})

onBeforeUnmount(() => {
  document.documentElement.classList.remove('theme-light')
})

const menus = [
  { name: 'admin-models', label: '模型管理', icon: 'memory' },
  { name: 'admin-usage', label: '用量统计', icon: 'analytics' },
  { name: 'admin-users', label: '用户管理', icon: 'people' },
  { name: 'admin-settings', label: '系统设置', icon: 'settings' },
]

function go(name: string): void {
  router.push({ name })
}

function exit(): void {
  router.push({ name: 'chat' })
  ui.pushToast('已返回工作台', 'info')
}
</script>

<template>
  <div class="admin-layout">
    <header class="topbar">
      <div class="brand">
        <div class="logo">A</div>
        <div>
          <h1>Admin Console</h1>
          <p>SmartOffice AI 管理后台</p>
        </div>
      </div>
      <div class="topbar-right">
        <button class="topbar-btn" aria-label="通知">
          <UiIcon name="notifications" :size="18" />
          <span class="dot"></span>
        </button>
        <button class="topbar-btn exit" @click="exit">
          <UiIcon name="logout" :size="16" />
          <span>返回工作台</span>
        </button>
        <div class="avatar">L</div>
      </div>
    </header>

    <div class="body">
      <aside class="side">
        <nav>
          <button
            v-for="m in menus"
            :key="m.name"
            class="menu-item"
            :class="{ active: route.name === m.name }"
            @click="go(m.name)"
          >
            <UiIcon :name="m.icon" :size="18" />
            <span>{{ m.label }}</span>
          </button>
        </nav>
      </aside>

      <main class="content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<style scoped>
.admin-layout {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--bg-page);
}

.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 56px;
  padding: 0 24px;
  background: var(--bg-card);
  border-bottom: 1px solid var(--border-base);
  flex: none;
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo {
  width: 36px;
  height: 36px;
  border-radius: var(--radius-md);
  background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
  color: #FFFFFF;
  font-weight: 700;
  font-size: 18px;
  display: grid;
  place-items: center;
}

.brand h1 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 2px;
}

.brand p {
  font-size: 12px;
  color: var(--text-secondary);
  margin: 0;
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.topbar-btn {
  position: relative;
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  transition: all 200ms;
}

.topbar-btn:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.topbar-btn.exit {
  width: auto;
  padding: 0 12px;
  gap: 6px;
  display: inline-flex;
  flex-direction: row;
  font-size: 13px;
}

.topbar-btn .dot {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 8px;
  height: 8px;
  background: var(--text-error);
  border: 2px solid var(--bg-card);
  border-radius: 50%;
}

.avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%);
  color: #FFFFFF;
  font-weight: 600;
  display: grid;
  place-items: center;
  font-size: 13px;
}

.body {
  display: flex;
  flex: 1;
  min-height: 0;
}

.side {
  width: 200px;
  background: var(--bg-card);
  border-right: 1px solid var(--border-base);
  padding: 16px 12px;
  flex: none;
}

.side nav {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: var(--radius-md);
  font-size: 14px;
  color: var(--text-secondary);
  text-align: left;
  transition: all 200ms;
}

.menu-item:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.menu-item.active {
  background: var(--bg-brand-soft);
  color: var(--brand-primary);
  border-left: 3px solid var(--brand-primary);
  padding-left: 9px;
}

.content {
  flex: 1;
  overflow-y: auto;
  padding: 32px;
}
</style>
