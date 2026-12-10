<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { useUserStore } from '../../stores/user'
import { useUiStore } from '../../stores/ui'
import { MOTTOS, pickMotto } from '../../utils/mottos'
import UiIcon from '../../components/UiIcon.vue'
import Modal from '../../components/Modal.vue'

const user = useUserStore()
const ui = useUiStore()

// 16 种 MBTI 类型
const MBTI_TYPES = [
  'INTJ', 'INTP', 'ENTJ', 'ENTP',
  'INFJ', 'INFP', 'ENFJ', 'ENFP',
  'ISTJ', 'ISFJ', 'ESTJ', 'ESFJ',
  'ISTP', 'ISFP', 'ESTP', 'ESFP',
] as const

const form = reactive({
  name: user.current?.name || '',
  mbti: (user.current?.mbti as typeof MBTI_TYPES[number]) || '' as typeof MBTI_TYPES[number] | '',
  email: user.current?.email || '',
  phone: user.current?.phone || '',
  company: user.current?.company || '',
  school: user.current?.school || '',
  bio: user.current?.bio || '',
})

/** 头部展示用的座右铭：优先用 store / 稳定哈希 / 默认 */
const displayMotto = computed(() =>
  user.current?.motto ||
  pickMotto(user.current?.id ?? '') ||
  MOTTOS[0]
)

/** 模态框：座右铭编辑 */
const mottoModalOpen = ref(false)
const mottoDraft = ref('')
const savingMotto = ref(false)

function openMottoModal(): void {
  mottoDraft.value = user.current?.motto ?? displayMotto.value
  mottoModalOpen.value = true
}

function closeMottoModal(): void {
  if (savingMotto.value) return
  mottoModalOpen.value = false
}

/** 模态框里随机抽一条 */
function pickRandomInModal(): void {
  if (MOTTOS.length <= 1) return
  let next = mottoDraft.value
  while (next === mottoDraft.value) {
    next = MOTTOS[Math.floor(Math.random() * MOTTOS.length)]
  }
  mottoDraft.value = next
}

async function saveMotto(): Promise<void> {
  const text = mottoDraft.value.trim()
  if (text.length > 30) {
    ui.pushToast('座右铭不能超过 30 字', 'error')
    return
  }
  savingMotto.value = true
  try {
    // 模拟 API（实际项目替换为真实接口）
    await new Promise((r) => setTimeout(r, 250))
    if (user.current) {
      user.current.motto = text
      localStorage.setItem('soa-user', JSON.stringify(user.current))
    }
    ui.pushToast('座右铭已更新', 'success')
    mottoModalOpen.value = false
  } catch {
    ui.pushToast('更新失败，请稍后重试', 'error')
  } finally {
    savingMotto.value = false
  }
}

const saving = ref(false)

async function save(): Promise<void> {
  if (!user.current) return
  saving.value = true
  try {
    // 模拟 API 调用（实际项目替换为真实接口）
    await new Promise((r) => setTimeout(r, 400))
    user.current.name = form.name
    user.current.mbti = form.mbti || undefined
    user.current.email = form.email
    user.current.phone = form.phone
    user.current.company = form.company
    user.current.school = form.school
    user.current.bio = form.bio
    ui.pushToast('个人资料已更新', 'success')
  } catch {
    ui.pushToast('保存失败，请稍后重试', 'error')
  } finally {
    saving.value = false
  }
}

function cancel(): void {
  form.name = user.current?.name || ''
  form.mbti = (user.current?.mbti as typeof MBTI_TYPES[number]) || ''
  form.email = user.current?.email || ''
  form.phone = user.current?.phone || ''
  form.company = user.current?.company || ''
  form.school = user.current?.school || ''
  form.bio = user.current?.bio || ''
  ui.pushToast('已重置为原始数据', 'info')
}

function changeAvatar(): void {
  ui.pushToast('打开头像选择器（占位）', 'info')
}
</script>

<template>
  <div class="profile">
    <header class="head">
      <h1>个人资料</h1>
      <p>管理你的基本信息和个人简介</p>
    </header>

    <section class="card avatar-card">
      <div class="avatar">
        <img v-if="user.current" :src="user.current.avatar" :alt="user.current.name" />
      </div>
      <div class="avatar-info">
        <h2>{{ user.current?.name }}</h2>
        <span v-if="user.current?.role === 'vip'" class="role-badge vip">
          <UiIcon name="workspace_premium" :size="14" /> VIP 用户
        </span>
        <span v-else-if="user.current?.role === 'admin'" class="role-badge admin">
          <UiIcon name="shield" :size="14" /> 管理员
        </span>
        <p class="motto" :title="displayMotto">
          <span class="motto-text">{{ displayMotto }}</span>
          <button
            class="motto-edit"
            type="button"
            @click="openMottoModal"
            title="更改座右铭"
            aria-label="更改座右铭"
          >
            <UiIcon name="edit" :size="12" />
            <span>更改</span>
          </button>
        </p>
        <button class="btn-ghost" @click="changeAvatar">
          <UiIcon name="photo_camera" :size="16" />
          <span>更换头像</span>
        </button>
      </div>
    </section>

    <section class="card form-card">
      <h3>基本资料</h3>
      <div class="form-grid">
        <div class="field">
          <label>用户名</label>
          <input v-model="form.name" type="text" placeholder="请输入用户名" />
        </div>
        <div class="field">
          <label>MBTI</label>
          <select v-model="form.mbti" class="select">
            <option value="">未填写</option>
            <option v-for="t in MBTI_TYPES" :key="t" :value="t">{{ t }}</option>
          </select>
        </div>
        <div class="field">
          <label>邮箱</label>
          <input v-model="form.email" type="email" placeholder="example@company.com" />
        </div>
        <div class="field">
          <label>手机号</label>
          <input v-model="form.phone" type="tel" placeholder="请输入手机号" maxlength="11" />
        </div>
        <div class="field">
          <label>公司</label>
          <input v-model="form.company" type="text" placeholder="请输入所在公司" maxlength="100" />
        </div>
        <div class="field">
          <label>学校</label>
          <input v-model="form.school" type="text" placeholder="请输入毕业院校" maxlength="100" />
        </div>
        <div class="field full">
          <label>个人简介</label>
          <textarea
            v-model="form.bio"
            rows="4"
            placeholder="介绍一下你自己..."
            maxlength="500"
          ></textarea>
          <span class="field-hint">{{ form.bio.length }} / 500</span>
        </div>
      </div>
      <div class="form-actions">
        <button class="btn-ghost" :disabled="saving" @click="cancel">取消</button>
        <button class="btn-primary" :disabled="saving" @click="save">
          <span v-if="saving" class="spinner" aria-hidden="true"></span>
          {{ saving ? '保存中…' : '保存修改' }}
        </button>
      </div>
    </section>

    <!-- 座右铭编辑弹窗 -->
    <Modal :open="mottoModalOpen" title="更改座右铭" width="460px" @close="closeMottoModal">
      <div class="motto-modal-body">
        <p class="motto-modal-hint">用一句话定义你的信条（最多 30 字）</p>
        <div class="motto-modal-input">
          <input
            v-model="mottoDraft"
            type="text"
            maxlength="30"
            placeholder="例如：让每一行代码都有温度"
            @keydown.enter="saveMotto"
          />
          <button
            type="button"
            class="motto-modal-shuffle"
            @click="pickRandomInModal"
            title="从候选库随机抽一条"
            aria-label="从候选库随机抽一条"
          >
            <UiIcon name="autorenew" :size="14" />
            <span>随机</span>
          </button>
        </div>
        <span class="motto-modal-count">{{ mottoDraft.length }} / 30</span>
      </div>
      <template #footer>
        <div class="modal-footer-actions">
          <button class="btn-ghost" :disabled="savingMotto" @click="closeMottoModal">取消</button>
          <button class="btn-primary" :disabled="savingMotto" @click="saveMotto">
            <span v-if="savingMotto" class="spinner" aria-hidden="true"></span>
            {{ savingMotto ? '保存中…' : '保存' }}
          </button>
        </div>
      </template>
    </Modal>
  </div>
</template>

<style scoped>
.profile {
  max-width: 720px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.head h1 {
  font-size: 22px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 4px;
}

.head p {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 0;
}

.card {
  padding: 24px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
}

.avatar-card {
  display: flex;
  align-items: center;
  gap: 24px;
}

.avatar {
  width: 96px;
  height: 96px;
  border-radius: 50%;
  overflow: hidden;
  background: var(--bg-hover);
  flex: none;
  box-shadow: 0 0 0 4px var(--bg-page);
}

.avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.avatar-info { flex: 1; }

.avatar-info h2 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 4px;
  display: inline-block;
  margin-right: 8px;
}

.role-badge {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  padding: 2px 8px;
  font-size: 11px;
  font-weight: 500;
  border-radius: var(--radius-full);
  vertical-align: middle;
}

.role-badge.vip {
  background: linear-gradient(135deg, #F59E0B 0%, #FBBF24 100%);
  color: #FFFFFF;
}

.role-badge.admin {
  background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%);
  color: #FFFFFF;
}

.avatar-info p {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 4px 0 12px;
}

.form-card h3 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 16px;
}

.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.field.full { grid-column: 1 / -1; }

.field label {
  font-size: 12px;
  font-weight: 500;
  color: var(--text-secondary);
}

.field input,
.field textarea,
.field select {
  width: 100%;
  padding: 10px 12px;
  background: var(--bg-page);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-md);
  font-size: 14px;
  color: var(--text-primary);
  font-family: inherit;
  transition: border-color 200ms, box-shadow 200ms;
}

.field input:focus,
.field textarea:focus,
.field select:focus {
  outline: none;
  border-color: var(--brand-primary);
  box-shadow: var(--shadow-focus);
}

.field select {
  cursor: pointer;
  appearance: none;
  -webkit-appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8' fill='none'%3E%3Cpath d='M1 1.5L6 6.5L11 1.5' stroke='%239CA3AF' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 12px center;
  padding-right: 36px;
}

.field-hint {
  font-size: 11px;
  color: var(--text-disabled);
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid var(--border-base);
}

.btn-ghost,
.btn-primary {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 10px 20px;
  border-radius: var(--radius-lg);
  font-size: 14px;
  font-weight: 500;
  transition: all 200ms;
}

.btn-ghost {
  background: var(--bg-page);
  color: var(--text-primary);
  border: 1px solid var(--border-base);
}

.btn-ghost:hover:not(:disabled) { background: var(--bg-hover); }

/* 座右铭（头部展示） */
.motto {
  display: flex;
  align-items: center;
  gap: 6px;
  margin: 4px 0 12px;
  padding: 0;
  font-size: 13px;
  font-style: italic;
  color: var(--text-secondary);
  line-height: 1.5;
  max-width: 100%;
}

.motto-text {
  flex: 1 1 auto;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.motto-edit {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  padding: 2px 8px;
  border: 1px solid var(--border-base);
  background: transparent;
  border-radius: 999px;
  color: var(--text-secondary);
  font-size: 11px;
  font-style: normal;
  cursor: pointer;
  flex: none;
  transition: background 200ms, color 200ms, border-color 200ms;
  font-family: inherit;
}

.motto-edit:hover {
  background: var(--bg-hover);
  border-color: var(--brand-primary);
  color: var(--brand-primary);
}

.motto-edit:active {
  transform: scale(0.96);
}

.motto-modal-body {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.motto-modal-hint {
  margin: 0 0 4px;
  font-size: 13px;
  color: var(--text-secondary);
}

.motto-modal-input {
  display: flex;
  gap: 8px;
  align-items: center;
}

.motto-modal-input input {
  flex: 1 1 auto;
  min-width: 0;
  padding: 10px 12px;
  background: var(--bg-page);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-md);
  font-size: 14px;
  color: var(--text-primary);
  font-family: inherit;
  transition: border-color 200ms, box-shadow 200ms;
}

.motto-modal-input input:focus {
  outline: none;
  border-color: var(--brand-primary);
  box-shadow: var(--shadow-focus);
}

.motto-modal-shuffle {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 8px 12px;
  border: 1px solid var(--border-base);
  background: var(--bg-page);
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  font-size: 13px;
  font-family: inherit;
  cursor: pointer;
  flex: none;
  transition: background 200ms, color 200ms, border-color 200ms;
}

.motto-modal-shuffle:hover {
  background: var(--bg-hover);
  border-color: var(--brand-primary);
  color: var(--brand-primary);
}

.motto-modal-count {
  font-size: 11px;
  color: var(--text-disabled);
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.modal-footer-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}

.btn-primary {
  background: var(--brand-gradient);
  color: #FFFFFF;
  box-shadow: 0 2px 8px rgba(99, 102, 241, 0.3);
}

.btn-primary:hover:not(:disabled) { background: var(--brand-gradient-hover); }

.btn-ghost:disabled,
.btn-primary:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}

.spinner {
  display: inline-block;
  width: 14px;
  height: 14px;
  border: 2px solid currentColor;
  border-top-color: transparent;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
  margin-right: 4px;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

@media (max-width: 640px) {
  .avatar-card { flex-direction: column; text-align: center; }
  .form-grid { grid-template-columns: 1fr; }
}
</style>
