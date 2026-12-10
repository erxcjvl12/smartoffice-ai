<script setup lang="ts">
/**
 * 登录页（简化版）
 * - 仅保留：用户名 + 密码
 * - 表单验证：用户名格式、密码非空、协议勾选
 * - 按钮状态：所有字段通过校验才可点击
 * - 错误提示：后端错误 + 字段级错误
 */
import { ref, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../../stores/user'
import { useUiStore } from '../../stores/ui'

const user = useUserStore()
const ui = useUiStore()
const router = useRouter()
const route = useRoute()

// ===================== 表单状态 =====================
const username = ref('')
const password = ref('')
const remember = ref(false)
const agreed = ref(false)
const showPwd = ref(false)
const loading = ref(false)
const error = ref('')

// 字段级错误（实时显示在输入框下）
const errors = ref<{ username?: string; password?: string }>({})

// ===================== 校验 =====================
/** 用户名：3-50 字符，仅字母/数字/下划线，不能以数字开头 */
const USERNAME_RE = /^[A-Za-z_][A-Za-z0-9_]*$/
const isValidUsername = computed(
  () => USERNAME_RE.test(username.value.trim()) && username.value.trim().length <= 50,
)

/** 实时字段校验（用于按钮启用 + 字段级错误） */
function validateField(field: 'username' | 'password', showErrors = true): boolean {
  const val = field === 'username' ? username.value.trim() : password.value
  let msg = ''
  if (field === 'username') {
    if (!val) msg = '请输入用户名'
    else if (val.length < 3) msg = '用户名至少 3 个字符'
    else if (val.length > 50) msg = '用户名最多 50 个字符'
    else if (!USERNAME_RE.test(val)) msg = '只能包含字母、数字、下划线，且不能以数字开头'
  } else {
    if (!val) msg = '请输入密码'
    else if (val.length < 8) msg = '密码至少 8 位'
    else if (val.length > 32) msg = '密码最多 32 位'
  }
  if (showErrors) {
    if (msg) errors.value[field] = msg
    else delete errors.value[field]
  }
  return !msg
}

function onUsernameBlur(): void {
  if (username.value) validateField('username')
}
function onPasswordBlur(): void {
  if (password.value) validateField('password')
}

const canSubmit = computed(
  () =>
    isValidUsername.value &&
    password.value.length >= 8 &&
    password.value.length <= 32 &&
    agreed.value &&
    !loading.value,
)

// ===================== 提交 =====================
async function submit(): Promise<void> {
  error.value = ''
  // 触发全量校验（显示所有错误）
  const okU = validateField('username')
  const okP = validateField('password')
  if (!okU || !okP) {
    ui.pushToast('请检查表单填写', 'warning')
    return
  }
  if (!agreed.value) {
    ui.pushToast('请先阅读并同意《隐私协议》与《服务条款》', 'warning')
    return
  }
  if (!canSubmit.value) return

  loading.value = true
  try {
    await user.login({
      username: username.value.trim(),
      password: password.value,
      remember: remember.value,
    })
    ui.pushToast('登录成功！欢迎回来 🎉', 'success')
    const redirect = (route.query.redirect as string) || '/'
    router.push(redirect)
  } catch (err) {
    const msg = err instanceof Error ? err.message : '登录失败，请检查账号密码'
    error.value = msg
    ui.pushToast(msg, 'error')
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="auth-page">
    <div class="ambient-glow" aria-hidden="true"></div>

    <main class="card" aria-labelledby="login-title">
      <div class="ambient-strip" aria-hidden="true"></div>

      <header class="logo-area">
        <div class="logo" aria-hidden="true">
          <span class="rocket material-symbols-outlined">rocket_launch</span>
        </div>
        <h1 id="login-title">SmartOffice AI</h1>
        <p class="subtitle">智能办公助手平台</p>
      </header>

      <form class="form" @submit.prevent="submit" novalidate>
        <!-- 用户名 -->
        <div class="input-box" :class="{ 'has-error': errors.username }">
          <span class="leading material-symbols-outlined" aria-hidden="true">person</span>
          <input
            id="username"
            v-model="username"
            type="text"
            name="username"
            placeholder="用户名"
            autocomplete="username"
            spellcheck="false"
            :aria-invalid="!!errors.username"
            @blur="onUsernameBlur"
            @input="errors.username = ''"
          />
        </div>
        <p v-if="errors.username" class="field-err" role="alert">{{ errors.username }}</p>

        <!-- 密码 -->
        <div class="input-box" :class="{ 'has-error': errors.password }">
          <span class="leading material-symbols-outlined" aria-hidden="true">lock</span>
          <input
            id="password"
            v-model="password"
            :type="showPwd ? 'text' : 'password'"
            name="password"
            placeholder="密码"
            autocomplete="current-password"
            :aria-invalid="!!errors.password"
            @blur="onPasswordBlur"
            @input="errors.password = ''"
          />
          <button
            type="button"
            class="trailing"
            :aria-label="showPwd ? '隐藏密码' : '显示密码'"
            @click="showPwd = !showPwd"
          >
            <span class="material-symbols-outlined">{{ showPwd ? 'visibility_off' : 'visibility' }}</span>
          </button>
        </div>
        <p v-if="errors.password" class="field-err" role="alert">{{ errors.password }}</p>

        <!-- 记住我 -->
        <div class="options">
          <label class="check">
            <input v-model="remember" type="checkbox" />
            <span>记住我</span>
          </label>
        </div>

        <!-- 登录按钮 -->
        <button type="submit" class="submit" :disabled="!canSubmit">
          <span v-if="loading" class="spinner" aria-hidden="true"></span>
          <span>{{ loading ? '登录中…' : '登录' }}</span>
        </button>

        <p v-if="error" class="form-error" role="alert">{{ error }}</p>
      </form>

      <!-- 立即注册引导 -->
      <p class="register-cta">
        <span>还没有账号？</span>
        <router-link to="/register" class="register-link">
          立即注册
          <span class="material-symbols-outlined arrow" aria-hidden="true">arrow_forward</span>
        </router-link>
      </p>

      <!-- 分隔线 -->
      <div class="divider" role="separator">
        <span>或使用以下方式</span>
      </div>

      <!-- 第三方登录 -->
      <div class="third-party">
        <button type="button" aria-label="微信登录" class="third-btn">
          <span class="material-symbols-outlined">chat</span>
        </button>
        <button type="button" aria-label="企业微信登录" class="third-btn">
          <span class="material-symbols-outlined">business_center</span>
        </button>
        <button type="button" aria-label="钉钉登录" class="third-btn">
          <span class="material-symbols-outlined">tag</span>
        </button>
      </div>

      <!-- 协议与底栏 -->
      <footer class="auth-foot">
        <label class="agreement">
          <input v-model="agreed" type="checkbox" />
          <span>
            我已阅读并同意
            <a href="#" @click.prevent>《隐私协议》</a>
            与
            <a href="#" @click.prevent>《服务条款》</a>
          </span>
        </label>

        <div class="safety">
          <span class="safety-item">
            <span class="material-symbols-outlined" aria-hidden="true">verified_user</span>
            数据安全
          </span>
          <span class="safety-item">
            <span class="material-symbols-outlined" aria-hidden="true">shield</span>
            隐私保护
          </span>
          <span class="safety-item">
            <span class="material-symbols-outlined" aria-hidden="true">domain</span>
            企业级部署
          </span>
        </div>
      </footer>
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
  background: radial-gradient(circle at center, #1A1A2E 0%, #0F0F1A 100%);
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

/* ============ 卡片 ============ */
.card {
  position: relative;
  width: 100%;
  max-width: 420px;
  padding: 32px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-3xl);
  box-shadow: var(--shadow-modal);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  animation: cardIn 300ms var(--ease-out);
  overflow: hidden;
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
  opacity: 0.5;
  border-radius: var(--radius-full);
  pointer-events: none;
}

@keyframes cardIn {
  from { opacity: 0; transform: translateY(8px); }
  to   { opacity: 1; transform: translateY(0); }
}

/* ============ 顶部 Logo 区 ============ */
.logo-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  margin-bottom: 24px;
}

.logo {
  width: 64px;
  height: 64px;
  display: grid;
  place-items: center;
  background: var(--bg-hover);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-3xl);
  color: var(--brand-primary);
  margin-bottom: 16px;
  box-shadow: var(--shadow-card);
}

.rocket {
  font-size: 36px;
  font-variation-settings: 'FILL' 1, 'wght' 600, 'GRAD' 0, 'opsz' 48;
  line-height: 1;
}

.logo-area h1 {
  font-size: 28px;
  font-weight: 700;
  line-height: 34px;
  letter-spacing: -0.02em;
  color: var(--text-primary);
  margin: 0 0 8px;
}

.subtitle {
  font-size: 14px;
  line-height: 22px;
  color: var(--text-secondary);
  margin: 0;
}

/* ============ 表单 ============ */
.form {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.input-box {
  position: relative;
  display: flex;
  align-items: center;
  background: #1b1a26;
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  height: 48px;
  padding: 0 12px;
  transition: border-color var(--dur-base), box-shadow var(--dur-base);
}

.input-box:focus-within {
  border-color: var(--brand-primary);
  box-shadow: var(--shadow-focus);
}

.input-box.has-error {
  border-color: var(--text-error);
}

.input-box.has-error:focus-within {
  box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.15);
}

.input-box .leading,
.input-box .trailing {
  display: grid;
  place-items: center;
  color: var(--text-secondary);
  font-size: 20px;
  line-height: 1;
  flex: none;
}

.input-box .leading {
  margin-right: 8px;
}

.input-box .trailing {
  width: 28px;
  height: 28px;
  border-radius: 6px;
  margin-left: 4px;
  cursor: pointer;
  transition: color 150ms, background 150ms;
}

.input-box .trailing:hover {
  color: var(--text-primary);
  background: var(--bg-hover);
}

.input-box input {
  flex: 1;
  min-width: 0;
  height: 100%;
  background: transparent;
  border: 0;
  outline: 0;
  padding: 0;
  font-size: 14px;
  line-height: 22px;
  color: var(--text-primary);
}

.input-box input::placeholder {
  color: var(--text-disabled);
}

.field-err {
  font-size: 12px;
  line-height: 18px;
  color: var(--text-error);
  margin: -4px 0 0 4px;
}

/* ============ 选项行 ============ */
.options {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 4px;
}

.check {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  line-height: 18px;
  color: var(--text-secondary);
  cursor: pointer;
  user-select: none;
}

.check input {
  width: 16px;
  height: 16px;
  border-radius: 4px;
  border: 1px solid var(--border-base);
  background: #1b1a26;
  accent-color: var(--brand-primary);
  cursor: pointer;
}

/* ============ 登录按钮 ============ */
.submit {
  width: 100%;
  height: 48px;
  background: var(--brand-gradient);
  color: #FFFFFF;
  border-radius: var(--radius-lg);
  font-size: 14px;
  font-weight: 500;
  line-height: 14px;
  letter-spacing: 0.02em;
  box-shadow: var(--shadow-brand-soft);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  transition: background var(--dur-base), transform 100ms, box-shadow var(--dur-base), filter var(--dur-base);
  margin-top: 4px;
}

.submit:hover:not(:disabled) {
  filter: brightness(1.08);
}

.submit:active:not(:disabled) {
  transform: scale(0.98);
  background: var(--brand-primary-active);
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
  border: 2px solid rgba(255, 255, 255, 0.35);
  border-top-color: #FFFFFF;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.form-error {
  text-align: center;
  font-size: 12px;
  line-height: 18px;
  color: var(--text-error);
  margin: 4px 0 0;
}

/* ============ 立即注册引导 ============ */
.register-cta {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  margin: 20px 0 0;
  font-size: 13px;
  line-height: 18px;
  color: var(--text-secondary);
  text-align: center;
}

.register-link {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  color: var(--text-link);
  font-weight: 500;
  transition: color var(--dur-fast), gap var(--dur-fast);
  cursor: pointer;
}

.register-link:hover {
  color: var(--brand-primary);
  gap: 6px;
}

.register-link:active {
  transform: scale(0.97);
}

.register-link:focus-visible {
  outline: none;
  color: var(--brand-primary);
  text-decoration: underline;
  text-underline-offset: 3px;
}

.register-link .arrow {
  font-size: 16px;
  line-height: 1;
  transition: transform var(--dur-fast);
}

.register-link:hover .arrow {
  transform: translateX(2px);
}

/* ============ 分隔线 ============ */
.divider {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 24px 0 16px;
  font-size: 12px;
  line-height: 18px;
  color: var(--text-secondary);
}

.divider::before,
.divider::after {
  content: '';
  flex: 1;
  height: 1px;
  background: var(--border-base);
}

/* ============ 第三方登录 ============ */
.third-party {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-bottom: 24px;
}

.third-btn {
  width: 48px;
  height: 48px;
  display: grid;
  place-items: center;
  background: #1b1a26;
  border: 1px solid var(--border-base);
  border-radius: 9999px;
  color: var(--text-secondary);
  transition: background 150ms, border-color 150ms, color 150ms, transform 100ms;
}

.third-btn:hover {
  background: var(--bg-hover);
  border-color: var(--brand-primary);
  color: var(--text-primary);
}

.third-btn:active {
  transform: scale(0.94);
}

.third-btn :deep(.material-symbols-outlined) {
  font-size: 22px;
  line-height: 1;
}

/* ============ 协议 / 底栏 ============ */
.auth-foot {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.agreement {
  display: inline-flex;
  align-items: flex-start;
  gap: 6px;
  max-width: 90%;
  font-size: 12px;
  line-height: 18px;
  color: var(--text-secondary);
  cursor: pointer;
  text-align: left;
  user-select: none;
}

.agreement input {
  margin-top: var(--space-1);
  width: 14px;
  height: 14px;
  flex: none;
  border-radius: 4px;
  border: 1px solid var(--border-base);
  background: #1b1a26;
  accent-color: var(--brand-primary);
  cursor: pointer;
}

.agreement a {
  color: var(--text-link);
}

.agreement a:hover {
  color: var(--brand-primary);
  text-decoration: underline;
}

.safety {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: var(--space-2);
  opacity: 0.6;
}

.safety-item {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 10px;
  color: var(--text-disabled);
}

.safety-item :deep(.material-symbols-outlined) {
  font-size: 14px;
  line-height: 1;
}

/* ============ 响应式 ============ */
@media (max-width: 480px) {
  .card {
    padding: 24px 20px;
    border-radius: var(--radius-xl);
  }
  .logo-area h1 {
    font-size: 24px;
    line-height: 32px;
  }
  .agreement {
    max-width: 100%;
  }
  .safety {
    flex-wrap: wrap;
    justify-content: center;
    gap: 10px;
  }
}
</style>
