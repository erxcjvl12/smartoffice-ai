<script setup lang="ts">
import UiIcon from '../components/UiIcon.vue'
import BottomNav from '../components/mobile/BottomNav.vue'
import { useUserStore } from '../stores/user'
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const user = useUserStore()
const router = useRouter()
const showModel = ref(false)

function goSettings(): void {
  router.push({ name: 'settings-profile' })
}
</script>

<template>
  <div class="mobile">
    <header class="top-bar">
      <div class="brand">
        <div class="logo">S</div>
        <span>SmartOffice</span>
      </div>
      <div class="right">
        <button class="icon-btn" aria-label="选择模型" @click="showModel = !showModel">
          <UiIcon name="memory" :size="20" />
        </button>
        <button class="avatar" aria-label="个人中心" @click="goSettings">
          {{ user.current?.name?.charAt(0) || 'U' }}
        </button>
      </div>
    </header>

    <main class="content">
      <router-view v-slot="{ Component }">
        <transition name="page" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>

    <BottomNav />
  </div>
</template>

<style scoped>
.mobile {
  position: relative;
  min-height: 100vh;
  background: var(--bg-page);
  display: flex;
  flex-direction: column;
  max-width: 428px;
  min-width: 320px;
  margin: 0 auto;
  box-shadow: 0 0 40px rgba(0, 0, 0, 0.3);
}

.top-bar {
  position: sticky;
  top: 0;
  z-index: var(--z-header);
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 56px;
  padding: 0 var(--space-4);
  background: var(--bg-page);
  border-bottom: 1px solid var(--border-base);
}

.brand {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.logo {
  width: 28px;
  height: 28px;
  background: var(--brand-gradient);
  border-radius: 8px;
  display: grid;
  place-items: center;
  color: #fff;
  font-size: 14px;
  font-weight: 700;
}

.right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.icon-btn {
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-full);
  color: var(--text-secondary);
  transition: background 150ms, color 150ms;
}

.icon-btn:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--brand-gradient);
  display: grid;
  place-items: center;
  color: #fff;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}

.content {
  flex: 1;
  overflow-y: auto;
  padding-bottom: 80px; /* 留出 BottomNav 高度 */
}

.page-enter-active,
.page-leave-active {
  transition: opacity 200ms ease-out;
}
.page-enter-from,
.page-leave-to {
  opacity: 0;
}
</style>
