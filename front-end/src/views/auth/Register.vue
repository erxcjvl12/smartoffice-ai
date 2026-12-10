<script setup lang="ts">
/**
 * 注册页（简化版）
 * - 仅保留：用户名 + 密码 + 确认密码
 * - 表单验证：用户名格式、密码强度、两次密码一致、协议勾选
 * - 按钮状态：所有字段通过校验 + 用户名可用才可点击
 * - 错误提示：字段级 + 后端错误透传
 */
import { ref, computed, onBeforeUnmount } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../../stores/user'
import { useUiStore } from '../../stores/ui'
import { authApi } from '../../api/auth'
import {
  debounce,
  isUsername,
  passwordStrength,
  suggestUsernames,
  withRetry,
} from '../../utils/helpers'

const user = useUserStore()
const ui = useUiStore()
const router = useRouter()
const route = useRoute()

// ===================== 表单状态 =====================
const form = ref({
  username: '',
  password: '',
  confirm: '',
  agreed: false,
})

const loading = ref(false)
const showPwd = ref(false)
const showConfirm = ref(false)
const errors = ref<Record<string, string>>({})

// 用户名可用性：'idle' | 'checking' | 'available' | 'taken' | 'error'
type AvailabilityState = 'idle' | 'checking' | 'available' | 'taken' | 'error'
const availability = ref<AvailabilityState>('idle')

// 注册成功状态
const success = ref<{ username: string; redirectIn: number } | null>(null)

const redirectTo = computed(() => {
  const r = route.query.redirect
  if (typeof r === 'string' && r.startsWith('/')) return r
  return '/'
})

// ===================== 密码强度 =====================
const strength = computed(() => passwordStrength(form.value.password))
const strengthLabel = computed(() => ['', '弱', '中', '强', '极强'][strength.value])
const strengthColor = computed(
  () => ['', '#EF4444', '#F59E0B', '#22C55E', '#10B981'][strength.value],
)
const strengthWidth = computed(() => `${(strength.value / 4) * 100}%`)

const passwordChecks = computed(() => ({
  length: form.value.password.length >= 8,
  upper: /[A-Z]/.test(form.value.password),
  lower: /[a-z]/.test(form.value.password),
  digit: /[0-9]/.test(form.value.password),
}))

// ===================== 校验 =====================
const USERNAME_RE = /^[A-Za-z_][A-Za-z0-9_]*$/
const usernameValid = computed(
  () => USERNAME_RE.test(form.value.username) &&
    form.value.username.length >= 3 &&
    form.value.username.length <= 50,
)
const passwordValid = computed(() => form.value.password.length >= 8 && form.value.password.length <= 32)
const confirmValid = computed(
  () => form.value.confirm.length > 0 && form.value.confirm === form.value.password,
)

const canSubmit = computed(
  () =>
    usernameValid.value &&
    availability.value === 'available' &&
    passwordValid.value &&
    confirmValid.value &&
    form.value.agreed &&
    !loading.value,
)

// 用户名提示文案
const usernameHint = computed(() => {
  if (availability.value === 'taken') return '该用户名已被占用'
  if (availability.value === 'error') return '可用性检查失败（不影响提交）'
  if (availability.value === 'checking') return '检测中…'
  if (availability.value === 'available') return '✓ 用户名可用'
  return '3-50 字符，字母/数字/下划线，不能以数字开头'
})
const usernameHintState = computed<'neutral' | 'success' | 'warning' | 'error'>(() => {
  if (availability.value === 'available') return 'success'
  if (availability.value === 'taken' || availability.value === 'error') return 'error'
  return 'neutral'
})

// 用户名建议
const usernameSuggestions = computed(() => {
  if (availability.value !== 'taken') return []
  return suggestUsernames(form.value.username, 3)
})

function applyUsernameSuggestion(s: string) {
  form.value.username = s
  onUsernameChange(s)
}

// ===================== 实时校验函数 =====================
function validateField(field: string, showErrors = true): boolean {
  let msg = ''
  if (field === 'username') {
    const v = form.value.username
    if (!v) msg = '请输入用户名'
    else if (v.length < 3) msg = '用户名至少 3 个字符'
    else if (v.length > 50) msg = '用户名最多 50 个字符'
    else if (!USERNAME_RE.test(v)) msg = '只能包含字母、数字、下划线，且不能以数字开头'
  } else if (field === 'password') {
    const v = form.value.password
    if (!v) msg = '请输入密码'
    else if (v.length < 8) msg = '密码至少 8 位'
    else if (v.length > 32) msg = '密码最多 32 位'
  } else if (field === 'confirm') {
    if (!form.value.confirm) msg = '请再次输入密码'
    else if (form.value.confirm !== form.value.password) msg = '两次输入的密码不一致'
  } else if (field === 'agreed') {
    if (!form.value.agreed) msg = '请先同意用户协议与隐私政策'
  }
  if (showErrors) {
    if (msg) errors.value[field] = msg
    else delete errors.value[field]
  }
  return !msg
}

// ===================== 用户名可用性检查 =====================
const checkUsernameDebounced = debounce(async (val: string) => {
  if (!usernameValid.value) {
    availability.value = 'idle'
    return
  }
  availability.value = 'checking'
  const res = await authApi.checkAvailability(val)
  if (val !== form.value.username) return
  if (res === null) {
    availability.value = 'error'
    return
  }
  availability.value = res.available ? 'available' : 'taken'
}, 500)

function onUsernameChange(v: string): void {
  form.value.username = v
  delete errors.value.username
  availability.value = 'idle'
  if (usernameValid.value) checkUsernameDebounced(v)
  else checkUsernameDebounced.cancel()
}

onBeforeUnmount(() => {
  checkUsernameDebounced.cancel()
})

// ===================== 提交 =====================
async function submit(): Promise<void> {
  if (!canSubmit.value || loading.value) return
  // 全量校验
  const okU = validateField('username')
  const okP = validateField('password')
  const okC = validateField('confirm')
  const okA = validateField('agreed')
  if (!okU || !okP || !okC || !okA) {
    ui.pushToast('请检查表单填写', 'error')
    return
  }

  loading.value = true
  try {
    await withRetry(
      () =>
        user.register({
          username: form.value.username,
          password: form.value.password,
        }),
      {
        retries: 1,
        delay: 1000,
        shouldRetry: (err) => {
          const msg = err instanceof Error ? err.message : ''
          return /网络|超时|Network|timeout/i.test(msg)
        },
      },
    )

    // 显示成功页（不直接跳转）
    success.value = {
      username: form.value.username,
      redirectIn: 3,
    }
    startRedirectCountdown()
  } catch (err) {
    const msg = err instanceof Error ? err.message : '注册失败，请稍后重试'
    ui.pushToast(msg, 'error')

    if (/用户名.*已.*占用|USERNAME_TAKEN|已被占用/i.test(msg)) {
      availability.value = 'taken'
    } else if (/密码|强度|password/i.test(msg)) {
      errors.value.password = msg
    }
  } finally {
    loading.value = false
  }
}

// ===================== 成功页倒计时 =====================
let countdownTimer: ReturnType<typeof setInterval> | null = null
function startRedirectCountdown(): void {
  countdownTimer = setInterval(() => {
    if (!success.value) return
    success.value.redirectIn--
    if (success.value.redirectIn <= 0) {
      stopCountdown()
      router.replace(redirectTo.value)
    }
  }, 1000)
}
function stopCountdown(): void {
  if (countdownTimer) {
    clearInterval(countdownTimer)
    countdownTimer = null
  }
}
function goNow(): void {
  stopCountdown()
  router.replace(redirectTo.value)
}
onBeforeUnmount(stopCountdown)
</script>

<template>
  <div class="auth-page">
    <div class="ambient-glow" aria-hidden="true"></div>

    <!-- 注册表单 -->
    <main v-if="!success" class="card">
      <div class="ambient-strip" aria-hidden="true"></div>
      <header class="logo-area">
        <div class="logo" aria-hidden="true">
          <span class="material-symbols-outlined filled">person_add</span>
        </div>
        <h1>创建新账号</h1>
        <p>开启智能办公新时代</p>
      </header>

      <form class="form" @submit.prevent="submit" novalidate>
        <!-- 用户名 -->
        <div class="field" :class="{ 'has-error': errors.username }">
          <label for="reg-username" class="label">
            <span class="material-symbols-outlined" aria-hidden="true">person</span>
            <span>用户名</span>
          </label>
          <div class="input-wrap">
            <input
              id="reg-username"
              v-model="form.username"
              type="text"
              placeholder="3-50 字符，字母/数字/下划线"
              autocomplete="username"
              spellcheck="false"
              :aria-invalid="!!errors.username"
              :aria-describedby="errors.username ? 'username-err' : 'username-hint'"
              @input="onUsernameChange(($event.target as HTMLInputElement).value)"
              @blur="validateField('username')"
            />
          </div>
          <p v-if="errors.username" id="username-err" class="msg msg-error" role="alert">
            <span class="material-symbols-outlined">error</span>
            {{ errors.username }}
          </p>
          <p v-else id="username-hint" class="msg" :class="`msg-${usernameHintState}`">
            <span v-if="usernameHintState === 'success'" class="material-symbols-outlined">check_circle</span>
            {{ usernameHint }}
          </p>
        </div>

        <!-- 用户名建议 -->
        <div v-if="usernameSuggestions.length" class="suggestions">
          <span class="suggestion-label">试试：</span>
          <button
            v-for="s in usernameSuggestions"
            :key="s"
            type="button"
            class="suggestion-chip"
            @click="applyUsernameSuggestion(s)"
          >
            {{ s }}
          </button>
        </div>

        <!-- 密码 -->
        <div class="field" :class="{ 'has-error': errors.password }">
          <label for="reg-password" class="label">
            <span class="material-symbols-outlined" aria-hidden="true">lock</span>
            <span>密码</span>
          </label>
          <div class="input-wrap">
            <input
              id="reg-password"
              v-model="form.password"
              :type="showPwd ? 'text' : 'password'"
              placeholder="8-32 位，含大小写字母和数字"
              autocomplete="new-password"
              :aria-invalid="!!errors.password"
              @input="errors.password = ''"
              @blur="validateField('password')"
            />
            <button
              type="button"
              class="suffix"
              :aria-label="showPwd ? '隐藏密码' : '显示密码'"
              @click="showPwd = !showPwd"
            >
              <span class="material-symbols-outlined">{{ showPwd ? 'visibility_off' : 'visibility' }}</span>
            </button>
          </div>
          <p v-if="errors.password" class="msg msg-error" role="alert">
            <span class="material-symbols-outlined">error</span>
            {{ errors.password }}
          </p>
        </div>

        <!-- 密码强度 + 要求清单 -->
        <div v-if="form.password" class="strength-area">
          <div class="strength">
            <div class="strength-bar">
              <div class="strength-fill" :style="{ width: strengthWidth, background: strengthColor }"></div>
            </div>
            <span :style="{ color: strengthColor }">密码强度：{{ strengthLabel }}</span>
          </div>
          <ul class="checks">
            <li :class="{ ok: passwordChecks.length }">
              <span class="material-symbols-outlined">{{ passwordChecks.length ? 'check_circle' : 'radio_button_unchecked' }}</span>
              至少 8 位
            </li>
            <li :class="{ ok: passwordChecks.upper }">
              <span class="material-symbols-outlined">{{ passwordChecks.upper ? 'check_circle' : 'radio_button_unchecked' }}</span>
              包含大写字母
            </li>
            <li :class="{ ok: passwordChecks.lower }">
              <span class="material-symbols-outlined">{{ passwordChecks.lower ? 'check_circle' : 'radio_button_unchecked' }}</span>
              包含小写字母
            </li>
            <li :class="{ ok: passwordChecks.digit }">
              <span class="material-symbols-outlined">{{ passwordChecks.digit ? 'check_circle' : 'radio_button_unchecked' }}</span>
              包含数字
            </li>
          </ul>
        </div>

        <!-- 确认密码 -->
        <div class="field" :class="{ 'has-error': errors.confirm }">
          <label for="reg-confirm" class="label">
            <span class="material-symbols-outlined" aria-hidden="true">lock_reset</span>
            <span>确认密码</span>
          </label>
          <div class="input-wrap">
            <input
              id="reg-confirm"
              v-model="form.confirm"
              :type="showConfirm ? 'text' : 'password'"
              placeholder="再次输入密码"
              autocomplete="new-password"
              :aria-invalid="!!errors.confirm"
              @input="errors.confirm = ''"
              @blur="validateField('confirm')"
            />
            <button
              type="button"
              class="suffix"
              :aria-label="showConfirm ? '隐藏密码' : '显示密码'"
              @click="showConfirm = !showConfirm"
            >
              <span class="material-symbols-outlined">{{ showConfirm ? 'visibility_off' : 'visibility' }}</span>
            </button>
          </div>
          <p v-if="errors.confirm" class="msg msg-error" role="alert">
            <span class="material-symbols-outlined">error</span>
            {{ errors.confirm }}
          </p>
          <p v-else-if="form.confirm && confirmValid" class="msg msg-success">
            <span class="material-symbols-outlined">check_circle</span>
            两次密码一致
          </p>
        </div>

        <!-- 协议 -->
        <label class="agreement">
          <input
            type="checkbox"
            :checked="form.agreed"
            @change="(form.agreed = ($event.target as HTMLInputElement).checked); validateField('agreed')"
          />
          <span>
            我已阅读并同意
            <a href="#" @click.prevent>《用户协议》</a> 与
            <a href="#" @click.prevent>《隐私政策》</a>
          </span>
        </label>
        <p v-if="errors.agreed" class="msg msg-error agreed-err" role="alert">
          <span class="material-symbols-outlined">error</span>
          {{ errors.agreed }}
        </p>

        <!-- 提交 -->
        <button type="submit" class="submit" :disabled="!canSubmit">
          <span v-if="loading" class="spinner" aria-hidden="true"></span>
          {{ loading ? '注册中…' : '注册' }}
        </button>
      </form>

      <p class="login-link">
        已有账号？<router-link to="/login">立即登录 →</router-link>
      </p>
    </main>

    <!-- 注册成功页 -->
    <main v-else class="card success-card">
      <div class="success-icon" aria-hidden="true">
        <span class="material-symbols-outlined">check_circle</span>
      </div>
      <h1>注册成功！</h1>
      <p class="welcome">欢迎加入，<strong>{{ success.username }}</strong></p>
      <div class="redirect-info">
        <span class="countdown">{{ success.redirectIn }}s</span>
        后自动跳转
      </div>
      <button class="go-now" @click="goNow">立即进入 →</button>
    </main>
  </div>
</template>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--space-4);
  background: radial-gradient(circle at center, #1a1a2e 0%, #0f0f1a 100%);
  position: relative;
  overflow: hidden;
}

.ambient-glow {
  position: absolute;
  top: 20%;
  left: 50%;
  transform: translateX(-50%);
  width: 600px;
  height: 600px;
  background: radial-gradient(circle, rgba(99, 102, 241, 0.15), transparent 70%);
  filter: blur(80px);
  pointer-events: none;
}

.card {
  position: relative;
  width: 100%;
  max-width: 480px;
  padding: 40px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-3xl);
  box-shadow: var(--shadow-modal);
  animation: fadeInUp 300ms var(--ease-out);
  max-height: 90vh;
  overflow-y: auto;
}

.ambient-strip {
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 128px;
  height: 4px;
  background: var(--brand-primary);
  filter: blur(8px);
  opacity: 0.6;
  border-radius: var(--radius-full);
}

.logo-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  margin-bottom: var(--space-6);
}

.logo {
  width: 64px;
  height: 64px;
  display: grid;
  place-items: center;
  background: var(--bg-hover);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-xl);
  color: var(--brand-primary);
  margin-bottom: var(--space-4);
}

.logo :deep(.material-symbols-outlined) {
  font-size: 36px;
}

.logo-area h1 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-2);
}

.logo-area p {
  font-size: var(--fs-body);
  color: var(--text-secondary);
  margin: 0;
}

.form {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

/* ============ 字段 ============ */
.field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.label {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
}

.label :deep(.material-symbols-outlined) {
  font-size: 16px;
}

.input-wrap {
  position: relative;
  display: flex;
  align-items: center;
  background: var(--bg-hover);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  height: 48px;
  padding: 0 12px 0 14px;
  transition: border-color var(--dur-base), box-shadow var(--dur-base);
}

.input-wrap:focus-within {
  border-color: var(--brand-primary);
  box-shadow: var(--shadow-focus);
}

.field.has-error .input-wrap {
  border-color: var(--text-error);
}

.field.has-error .input-wrap:focus-within {
  box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.15);
}

.input-wrap input {
  flex: 1;
  min-width: 0;
  height: 100%;
  background: transparent;
  border: 0;
  outline: 0;
  padding: 0;
  font-size: 14px;
  color: var(--text-primary);
}

.input-wrap input::placeholder {
  color: var(--text-disabled);
}

.suffix {
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  color: var(--text-secondary);
  border-radius: var(--radius-sm);
  margin-right: -4px;
  flex: none;
  transition: color var(--dur-fast);
  cursor: pointer;
}

.suffix:hover {
  color: var(--text-primary);
}

.suffix :deep(.material-symbols-outlined) {
  font-size: 18px;
}

.msg {
  font-size: 12px;
  padding: 0 4px;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  line-height: 18px;
}

.msg :deep(.material-symbols-outlined) {
  font-size: 14px;
}

.msg-error {
  color: var(--text-error);
}

.msg-success {
  color: #22c55e;
}

.msg-neutral {
  color: var(--text-disabled);
}

/* ============ 用户名建议 ============ */
.suggestions {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: -8px;
  font-size: var(--fs-body-sm);
  color: var(--text-secondary);
}

.suggestion-label {
  margin-right: 4px;
}

.suggestion-chip {
  padding: 4px 10px;
  background: var(--bg-hover);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-full);
  color: var(--brand-primary);
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--dur-fast);
}

.suggestion-chip:hover {
  background: var(--brand-primary);
  color: #fff;
  border-color: var(--brand-primary);
}

/* ============ 密码强度 ============ */
.strength-area {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: -8px;
}

.strength {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.strength-bar {
  flex: 1;
  height: 4px;
  background: var(--bg-hover);
  border-radius: var(--radius-full);
  overflow: hidden;
}

.strength-fill {
  height: 100%;
  transition: width 300ms var(--ease-out), background 300ms;
}

.strength span {
  font-size: var(--fs-body-sm);
  font-weight: 500;
  white-space: nowrap;
}

.checks {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4px 12px;
  font-size: 12px;
  color: var(--text-disabled);
}

.checks li {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.checks li :deep(.material-symbols-outlined) {
  font-size: 14px;
}

.checks li.ok {
  color: #22c55e;
}

/* ============ 协议 ============ */
.agreement {
  display: inline-flex;
  align-items: flex-start;
  gap: var(--space-2);
  font-size: var(--fs-body-sm);
  color: var(--text-secondary);
  cursor: pointer;
  margin-top: var(--space-2);
}

.agreement input {
  margin-top: 3px;
  width: 14px;
  height: 14px;
  accent-color: var(--brand-primary);
  flex: none;
}

.agreement a {
  color: var(--text-link);
}

.agreement a:hover {
  text-decoration: underline;
}

.agreed-err {
  margin-top: 4px;
  padding: 0 4px;
}

/* ============ 提交按钮 ============ */
.submit {
  width: 100%;
  height: 48px;
  background: var(--brand-gradient);
  color: #ffffff;
  border-radius: var(--radius-lg);
  font-size: 16px;
  font-weight: 600;
  margin-top: var(--space-4);
  transition: background var(--dur-base), transform var(--dur-fast);
  box-shadow: 0 4px 14px rgba(99, 102, 241, 0.3);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.submit:hover:not(:disabled) {
  background: var(--brand-gradient-hover);
  transform: translateY(-1px);
}

.submit:disabled {
  background: var(--bg-hover);
  color: var(--text-disabled);
  cursor: not-allowed;
  box-shadow: none;
}

.spinner {
  width: 16px;
  height: 16px;
  border: 2px solid currentColor;
  border-top-color: transparent;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.login-link {
  margin-top: var(--space-4);
  text-align: center;
  font-size: var(--fs-body);
  color: var(--text-secondary);
}

.login-link a {
  color: var(--text-link);
  font-weight: 500;
}

.login-link a:hover {
  text-decoration: underline;
}

/* ============ 成功页 ============ */
.success-card {
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 48px 40px;
}

.success-icon {
  width: 88px;
  height: 88px;
  border-radius: 50%;
  background: rgba(34, 197, 94, 0.15);
  color: #22c55e;
  display: grid;
  place-items: center;
  margin-bottom: 8px;
  animation: pop 500ms var(--ease-out);
}

.success-icon :deep(.material-symbols-outlined) {
  font-size: 56px;
}

@keyframes pop {
  0% { transform: scale(0); opacity: 0; }
  60% { transform: scale(1.15); }
  100% { transform: scale(1); opacity: 1; }
}

.success-card h1 {
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.welcome {
  font-size: var(--fs-body);
  color: var(--text-secondary);
  margin: 0;
}

.welcome strong {
  color: var(--brand-primary);
}

.redirect-info {
  margin-top: 16px;
  font-size: 13px;
  color: var(--text-disabled);
}

.countdown {
  display: inline-block;
  font-weight: 700;
  color: var(--brand-primary);
  font-variant-numeric: tabular-nums;
  min-width: 24px;
}

.go-now {
  margin-top: 8px;
  padding: 10px 24px;
  background: var(--brand-gradient);
  color: #ffffff;
  border-radius: var(--radius-lg);
  font-size: 14px;
  font-weight: 600;
  transition: background var(--dur-base), transform var(--dur-fast);
}

.go-now:hover {
  background: var(--brand-gradient-hover);
  transform: translateY(-1px);
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* ============ 响应式 ============ */
@media (max-width: 480px) {
  .card {
    padding: 28px 20px;
    border-radius: var(--radius-2xl);
  }
  .checks {
    grid-template-columns: 1fr;
  }
}
</style>
