<script setup lang="ts">
import { ref, computed } from 'vue'
import UiIcon from '../../components/UiIcon.vue'
import { useUiStore } from '../../stores/ui'
import Modal from '../../components/Modal.vue'

const ui = useUiStore()

const pwd = ref({ current: '', next: '', confirm: '' })
const twoFA = ref(true)

const strength = computed(() => {
  const v = pwd.value.next
  if (!v) return 0
  let s = 0
  if (v.length >= 8) s++
  if (/[A-Z]/.test(v)) s++
  if (/[0-9]/.test(v)) s++
  if (/[^A-Za-z0-9]/.test(v)) s++
  return s
})

const strengthLabel = computed(() => {
  return ['', '弱', '中', '强', '极强'][strength.value]
})

const strengthColor = computed(() => {
  return ['#6B6B80', '#EF4444', '#F59E0B', '#22C55E', '#22C55E'][strength.value]
})

const devices = ref([
  { id: 'd-1', name: 'MacBook Pro 16', os: 'macOS 15.0', location: '上海, 中国', time: '当前会话', current: true },
  { id: 'd-2', name: 'iPhone 15 Pro', os: 'iOS 18.0', location: '上海, 中国', time: '2 小时前', current: false },
  { id: 'd-3', name: 'Windows PC', os: 'Windows 11', location: '北京, 中国', time: '昨天 21:14', current: false },
])

const showDeleteModal = ref(false)

function changePassword(): void {
  if (!pwd.value.current || !pwd.value.next) {
    ui.pushToast('请填写完整密码信息', 'warning')
    return
  }
  if (pwd.value.next !== pwd.value.confirm) {
    ui.pushToast('两次输入的密码不一致', 'error')
    return
  }
  if (strength.value < 2) {
    ui.pushToast('密码强度不足', 'warning')
    return
  }
  ui.pushToast('密码修改成功', 'success')
  pwd.value = { current: '', next: '', confirm: '' }
}

function toggle2FA(): void {
  twoFA.value = !twoFA.value
  ui.pushToast(twoFA.value ? '两步验证已开启' : '两步验证已关闭', 'success')
}

function logoutDevice(id: string): void {
  devices.value = devices.value.filter(d => d.id !== id)
  ui.pushToast('已登出该设备', 'success')
}

function confirmDelete(): void {
  showDeleteModal.value = false
  ui.pushToast('账号注销请求已提交', 'info')
}
</script>

<template>
  <div class="security">
    <header class="head">
      <h1>账号安全</h1>
      <p>管理你的密码、登录设备与账号安全</p>
    </header>

    <section class="card">
      <h3>修改密码</h3>
      <div class="form">
        <div class="field">
          <label>当前密码</label>
          <input v-model="pwd.current" type="password" autocomplete="current-password" />
        </div>
        <div class="field">
          <label>新密码</label>
          <input v-model="pwd.next" type="password" autocomplete="new-password" />
          <div v-if="pwd.next" class="strength">
            <div class="bar">
              <div class="fill" :style="{ width: (strength * 25) + '%', background: strengthColor }"></div>
            </div>
            <span :style="{ color: strengthColor }">{{ strengthLabel }}</span>
          </div>
        </div>
        <div class="field">
          <label>确认新密码</label>
          <input v-model="pwd.confirm" type="password" autocomplete="new-password" />
        </div>
        <div class="form-actions">
          <button class="btn-primary" @click="changePassword">更新密码</button>
        </div>
      </div>
    </section>

    <section class="card">
      <h3>两步验证</h3>
      <p class="card-desc">开启后，登录时除密码外还需要一次性验证码</p>
      <div class="setting-row">
        <div>
          <strong>身份验证器</strong>
          <p>使用 Google Authenticator 或类似应用</p>
        </div>
        <button class="switch" :class="{ on: twoFA }" @click="toggle2FA" :aria-label="twoFA ? '关闭两步验证' : '开启两步验证'">
          <span class="knob"></span>
        </button>
      </div>
      <div class="setting-row">
        <div>
          <strong>备用邮箱</strong>
          <p>接收紧急登录通知</p>
        </div>
        <span class="meta">user***@example.com</span>
      </div>
    </section>

    <section class="card">
      <h3>登录设备</h3>
      <p class="card-desc">管理已登录的设备，可疑设备请及时登出</p>
      <table class="device-table">
        <thead>
          <tr>
            <th>设备</th>
            <th>位置</th>
            <th>最近活动</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="d in devices" :key="d.id">
            <td>
              <div class="device">
                <UiIcon :name="d.os.includes('iOS') ? 'phone_iphone' : d.os.includes('Windows') ? 'laptop_windows' : 'laptop_mac'" :size="20" />
                <div>
                  <strong>{{ d.name }}</strong>
                  <span>{{ d.os }}</span>
                </div>
              </div>
            </td>
            <td>{{ d.location }}</td>
            <td>
              <span :class="{ current: d.current }">{{ d.time }}</span>
            </td>
            <td>
              <button v-if="!d.current" class="row-btn" aria-label="登出设备" @click="logoutDevice(d.id)">登出</button>
              <span v-else class="tag-current">当前</span>
            </td>
          </tr>
        </tbody>
      </table>
    </section>

    <section class="card danger-card">
      <h3>危险操作</h3>
      <p class="card-desc">以下操作不可恢复，请谨慎</p>
      <button class="btn-danger" @click="showDeleteModal = true">
        <UiIcon name="delete_forever" :size="16" />
        <span>注销账号</span>
      </button>
    </section>

    <Modal
      :open="showDeleteModal"
      title="确认注销账号"
      @close="showDeleteModal = false"
    >
      <p>注销后你的所有数据将被永久删除，且无法恢复。是否继续？</p>
      <template #footer>
        <button class="btn-ghost" @click="showDeleteModal = false">取消</button>
        <button class="btn-danger" @click="confirmDelete">确认注销</button>
      </template>
    </Modal>
  </div>
</template>

<style scoped>
.security {
  max-width: 720px;
  display: flex;
  flex-direction: column;
  gap: var(--space-5);
}

.head h1 {
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.head p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 4px 0 var(--space-2);
}

.card {
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  padding: var(--space-5);
}

.card h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.card-desc {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 4px 0 var(--space-4);
}

.form {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  margin-top: var(--space-4);
}

.field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.field label {
  font-size: 12px;
  color: var(--text-secondary);
  font-weight: 500;
}

.field input {
  padding: 10px 12px;
  background: var(--bg-page);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-md);
  color: var(--text-primary);
  font-size: 14px;
  outline: 0;
  transition: border-color 200ms, box-shadow 200ms;
}

.field input:focus {
  border-color: var(--brand-primary);
  box-shadow: var(--shadow-focus);
}

.strength {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  margin-top: 4px;
}

.strength .bar {
  flex: 1;
  height: 4px;
  background: var(--bg-hover);
  border-radius: var(--radius-full);
  overflow: hidden;
}

.strength .fill {
  height: 100%;
  transition: width 200ms, background 200ms;
}

.strength span {
  font-size: 12px;
  font-weight: 500;
  min-width: 32px;
  text-align: right;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: var(--space-2);
}

.btn-primary {
  padding: 10px 20px;
  background: var(--brand-gradient);
  color: #fff;
  font-size: 14px;
  font-weight: 500;
  border-radius: var(--radius-md);
  transition: transform 150ms, box-shadow 200ms;
}

.btn-primary:hover {
  transform: translateY(-1px);
  box-shadow: var(--shadow-brand-soft);
}

.setting-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--space-3) 0;
  border-top: 1px solid var(--border-base);
}

.setting-row > div p {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 2px 0 0;
}

.setting-row .meta {
  font-size: 13px;
  color: var(--text-secondary);
}

.switch {
  width: 44px;
  height: 24px;
  background: var(--bg-hover);
  border-radius: var(--radius-full);
  position: relative;
  cursor: pointer;
  transition: background 200ms;
  flex: none;
}

.switch.on { background: var(--brand-primary); }

.switch .knob {
  position: absolute;
  top: 2px;
  left: 2px;
  width: 20px;
  height: 20px;
  background: #fff;
  border-radius: 50%;
  transition: transform 200ms;
}

.switch.on .knob { transform: translateX(20px); }

.device-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: var(--space-3);
  font-size: 13px;
}

.device-table th,
.device-table td {
  text-align: left;
  padding: 12px 8px;
  border-bottom: 1px solid var(--border-base);
  color: var(--text-secondary);
}

.device-table th {
  color: var(--text-disabled);
  font-weight: 500;
  font-size: 12px;
}

.device {
  display: flex;
  align-items: center;
  gap: 10px;
}

.device strong {
  display: block;
  color: var(--text-primary);
  font-weight: 500;
  font-size: 13px;
}

.device span {
  font-size: 12px;
  color: var(--text-disabled);
}

.device-table .current {
  color: var(--text-success);
  font-weight: 500;
}

.row-btn {
  padding: 4px 10px;
  font-size: 12px;
  color: var(--text-link);
  background: var(--bg-brand-soft);
  border-radius: var(--radius-sm);
  transition: background 150ms;
}

.row-btn:hover {
  background: rgba(99, 102, 241, 0.2);
}

.tag-current {
  font-size: 12px;
  padding: 2px 8px;
  background: rgba(34, 197, 94, 0.15);
  color: var(--text-success);
  border-radius: var(--radius-sm);
}

.danger-card {
  border-color: rgba(239, 68, 68, 0.3);
}

.danger-card h3 {
  color: var(--text-error);
}

.btn-danger {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 10px 18px;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.4);
  color: var(--text-error);
  font-size: 14px;
  font-weight: 500;
  border-radius: var(--radius-md);
  margin-top: var(--space-3);
  transition: background 150ms;
}

.btn-danger:hover {
  background: rgba(239, 68, 68, 0.2);
}

.btn-ghost {
  padding: 8px 16px;
  background: var(--bg-hover);
  color: var(--text-primary);
  border-radius: var(--radius-md);
  font-size: 14px;
}
</style>
