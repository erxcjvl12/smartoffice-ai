<script setup lang="ts">
import { ref, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../../stores/user'
import { useUiStore } from '../../stores/ui'
import Modal from '../../components/Modal.vue'
import UiIcon from '../../components/UiIcon.vue'

const route = useRoute()
const router = useRouter()
const user = useUserStore()
const ui = useUiStore()

const menus = [
  { name: 'settings-profile', label: '个人资料', icon: 'person' },
  { name: 'settings-theme', label: '主题外观', icon: 'palette' },
  { name: 'settings-notifications', label: '通知', icon: 'notifications' },
  { name: 'settings-usage', label: '我的用量', icon: 'analytics' },
  { name: 'settings-security', label: '安全', icon: 'lock' },
  { name: 'settings-subscription', label: '订阅', icon: 'workspace_premium' },
]

function goHome(): void {
  router.push({ name: 'chat' })
}

/* ===================== 退出登录流程 ===================== */

const showLogoutConfirm = ref(false)
const loggingOut = ref(false)
const cancelBtnRef = ref<HTMLButtonElement | null>(null)

/**
 * 打开确认弹窗，并自动聚焦"取消"按钮（防误操作）
 */
function openLogoutConfirm(): void {
  showLogoutConfirm.value = true
  nextTick(() => {
    cancelBtnRef.value?.focus()
  })
}

/**
 * 确认退出：完整流程
 * 1) loading 态：禁用按钮，防止重复提交
 * 2) 清除 localStorage 中的 soa-user / soa-token（容错：隐私模式可能抛错）
 * 3) 重置 user store（清空 current、token）
 * 4) 关闭确认弹窗
 * 5) 推送成功 toast
 * 6) router.replace 跳登录页（替换历史记录，防止浏览器后退键恢复登录态）
 * 7) 异常兜底：toast 提示
 */
async function confirmLogout(): Promise<void> {
  if (loggingOut.value) return
  loggingOut.value = true
  try {
    // 模拟接口请求耗时（真实项目替换为后端注销 API）
    await new Promise(resolve => setTimeout(resolve, 400))

    // 1) 清除本地存储
    try {
      localStorage.removeItem('soa-user')
      localStorage.removeItem('soa-token')
    } catch (storageErr) {
      // 隐私模式 / 存储被禁可能抛 QuotaExceededError 等
      console.warn('[logout] localStorage 清理失败：', storageErr)
    }

    // 2) 重置用户 store
    user.logout()

    // 3) 关闭确认弹窗
    showLogoutConfirm.value = false

    // 4) 成功提示
    ui.pushToast('已成功退出登录 👋', 'success')

    // 5) 跳登录页（用 replace 替换历史，避免后退键恢复）
    await router.replace({ name: 'login' })
  } catch (err) {
    console.error('[logout] 退出登录失败：', err)
    ui.pushToast('退出登录失败，请重试', 'error')
    loggingOut.value = false
  }
}
</script>

<template>
  <div class="settings-layout">
    <aside class="side">
      <button class="back-btn" type="button" aria-label="返回主页面" @click="goHome">
        <UiIcon name="arrow_back" :size="18" />
        <span>返回主页面</span>
      </button>

      <h2>设置</h2>
      <nav>
        <router-link
          v-for="m in menus"
          :key="m.name"
          :to="{ name: m.name }"
          class="menu-item"
          :class="{ active: route.name === m.name }"
        >
          <UiIcon :name="m.icon" :size="18" />
          <span>{{ m.label }}</span>
        </router-link>
      </nav>

      <!-- 退出登录：固定在侧边栏底部，分割线与菜单分组 -->
      <div class="side-footer">
        <div class="divider" aria-hidden="true"></div>
        <button
          class="logout-btn"
          type="button"
          aria-label="退出登录"
          @click="openLogoutConfirm"
        >
          <UiIcon name="logout" :size="18" />
          <span>退出登录</span>
        </button>
      </div>
    </aside>

    <main class="content">
      <router-view />
    </main>

    <!--
      退出登录确认弹窗
      - closeOnBackdrop: false（loading 中禁止关闭，防止误关导致数据未清理）
      - 焦点默认落在"取消"按钮，防误触
    -->
    <Modal
      :open="showLogoutConfirm"
      title="退出登录"
      width="420px"
      :close-on-backdrop="!loggingOut"
      @close="showLogoutConfirm = false"
    >
      <div class="logout-confirm" role="alertdialog" aria-labelledby="logout-confirm-title">
        <div class="warn-icon" aria-hidden="true">
          <UiIcon name="logout" :size="28" />
        </div>
        <p id="logout-confirm-title" class="confirm-text">确定要退出当前账户吗？</p>
        <p class="confirm-hint">退出后需要重新登录才能继续使用</p>
      </div>
      <template #footer>
        <button
          ref="cancelBtnRef"
          class="btn btn-ghost"
          type="button"
          :disabled="loggingOut"
          @click="showLogoutConfirm = false"
        >
          取消
        </button>
        <button
          class="btn btn-danger"
          type="button"
          :disabled="loggingOut"
          @click="confirmLogout"
        >
          <span v-if="loggingOut" class="spinner" aria-hidden="true"></span>
          <span>{{ loggingOut ? '退出中…' : '确认退出' }}</span>
        </button>
      </template>
    </Modal>
  </div>
</template>

<style scoped>
.settings-layout {
  display: grid;
  grid-template-columns: 200px 1fr;
  height: 100%;
  background: var(--bg-page);
}

.side {
  border-right: 1px solid var(--border-base);
  background: var(--bg-card);
  padding: 16px 12px 24px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.back-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  width: 100%;
  height: 36px;
  padding: 0 12px;
  border: 1px solid var(--border-base);
  border-radius: var(--radius-md);
  background: var(--bg-hover);
  color: var(--text-primary);
  font-size: 13px;
  font-weight: 500;
  transition: background var(--dur-base), border-color var(--dur-base), color var(--dur-base);
}

.back-btn:hover {
  background: var(--bg-brand-soft);
  border-color: var(--brand-primary);
  color: var(--brand-primary);
}

.back-btn:active {
  transform: scale(0.98);
}

.side h2 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  padding: 0 8px;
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

/* ===================== 退出登录区（底部固定） ===================== */
.side-footer {
  margin-top: auto;          /* 推到侧边栏底部 */
  padding-top: 8px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.divider {
  height: 1px;
  background: var(--border-base);
  margin: 0 8px;
}

.logout-btn {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  height: 40px;
  padding: 0 12px;
  background: transparent;
  color: var(--text-error);
  font-size: 14px;
  font-weight: 500;
  border-radius: var(--radius-md);
  border: 1px solid transparent;
  transition: background var(--dur-fast), border-color var(--dur-fast), color var(--dur-fast);
  cursor: pointer;
}

.logout-btn:hover {
  background: rgba(239, 68, 68, 0.1);
  border-color: rgba(239, 68, 68, 0.3);
  color: var(--text-error);
}

.logout-btn:active {
  transform: scale(0.98);
}

.logout-btn:focus-visible {
  outline: none;
  background: rgba(239, 68, 68, 0.1);
  border-color: var(--text-error);
  box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.15);
}

/* ===================== 内容区 ===================== */
.content {
  padding: 32px;
  overflow-y: auto;
}

/* ===================== 退出登录确认弹窗内容 ===================== */
.logout-confirm {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 8px 0 4px;
}

.warn-icon {
  width: 56px;
  height: 56px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-full);
  background: rgba(239, 68, 68, 0.12);
  color: var(--text-error);
  margin-bottom: 16px;
}

.confirm-text {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 6px;
  line-height: 1.5;
}

.confirm-hint {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 0;
  line-height: 1.5;
}

/* ===================== 弹窗按钮 ===================== */
.btn {
  height: 36px;
  padding: 0 16px;
  border-radius: var(--radius-md);
  font-size: 13px;
  font-weight: 500;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  cursor: pointer;
  transition: background var(--dur-fast), border-color var(--dur-fast), color var(--dur-fast),
    transform var(--dur-fast), box-shadow var(--dur-fast);
  border: 1px solid transparent;
}

.btn:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.btn-ghost {
  background: transparent;
  border-color: var(--border-base);
  color: var(--text-primary);
}

.btn-ghost:hover:not(:disabled) {
  background: var(--bg-hover);
  border-color: var(--text-secondary);
}

.btn-ghost:active:not(:disabled) {
  transform: scale(0.98);
}

.btn-danger {
  background: var(--text-error);
  color: #FFFFFF;
  box-shadow: 0 2px 6px rgba(239, 68, 68, 0.3);
}

.btn-danger:hover:not(:disabled) {
  background: #DC2626;
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.4);
}

.btn-danger:active:not(:disabled) {
  transform: scale(0.98);
  background: #B91C1C;
}

.spinner {
  width: 14px;
  height: 14px;
  border: 2px solid rgba(255, 255, 255, 0.35);
  border-top-color: #FFFFFF;
  border-radius: var(--radius-full);
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* ===================== 响应式 ===================== */
@media (max-width: 768px) {
  .settings-layout { grid-template-columns: 1fr; }
  .side { display: none; }
  .content { padding: 16px; }
}
</style>
