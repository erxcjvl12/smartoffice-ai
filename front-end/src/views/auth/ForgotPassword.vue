<script setup lang="ts">
/**
 * 忘记密码（两步式流程）
 *
 * Step 1 — 输入注册邮箱 + 获取 6 位验证码
 * Step 2 — 输入验证码 + 设置新密码
 * Step 3 — 成功提示，返回登录
 *
 * 设计要点：
 * - 60s 倒计时按钮
 * - 密码强度实时提示
 * - 错误信息从后端 message 直接透传
 * - 邮箱不存在时也显示"已发送"（防枚举，后端统一处理）
 */
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUiStore } from '../../stores/ui'
import { authApi } from '../../api/auth'
import FormField from '../../components/FormField.vue'
import { isEmail, passwordStrength, useCountdown } from '../../utils/helpers'

const router = useRouter()
const ui = useUiStore()

// ===================== 步骤状态 =====================
type Step = 'email' | 'reset' | 'done'
const step = ref<Step>('email')

// ===================== Step 1：邮箱 + 验证码 =====================
const email = ref('')
const verificationCode = ref('')
const emailValid = computed(() => isEmail(email.value))
const codeCountdown = useCountdown(60)
const sendingCode = ref(false)
const emailError = ref('')
const codeError = ref('')

async function sendCode() {
  if (sendingCode.value) return
  if (!emailValid.value) {
    emailError.value = '请输入有效的邮箱地址'
    return
  }
  if (codeCountdown.remaining.value > 0) return

  sendingCode.value = true
  try {
    await authApi.forgotPassword(email.value)
    codeCountdown.start(60)
    ui.pushToast('重置验证码已发送，请查收邮箱', 'success')
  } catch (err) {
    const msg = err instanceof Error ? err.message : '发送失败'
    ui.pushToast(msg, 'error')
  } finally {
    sendingCode.value = false
  }
}

function goStep2() {
  emailError.value = ''
  codeError.value = ''
  if (!emailValid.value) {
    emailError.value = '请输入有效的邮箱地址'
    return
  }
  if (verificationCode.value.length < 4) {
    codeError.value = '请输入 6 位验证码'
    return
  }
  step.value = 'reset'
}

// ===================== Step 2：设置新密码 =====================
const newPassword = ref('')
const confirmPassword = ref('')
const pwStrength = computed(() => passwordStrength(newPassword.value))
const pwStrengthLabel = computed(() => ['', '弱', '中', '强', '极强'][pwStrength.value])
const pwStrengthColor = computed(
  () => ['', '#EF4444', '#F59E0B', '#22C55E', '#10B981'][pwStrength.value],
)
const pwStrengthWidth = computed(() => `${(pwStrength.value / 4) * 100}%`)
const pwChecks = computed(() => ({
  length: newPassword.value.length >= 8,
  upper: /[A-Z]/.test(newPassword.value),
  lower: /[a-z]/.test(newPassword.value),
  digit: /[0-9]/.test(newPassword.value),
}))
const newPwError = ref('')
const confirmPwError = ref('')
const submitting = ref(false)

async function doReset() {
  newPwError.value = ''
  confirmPwError.value = ''
  if (newPassword.value.length < 8) {
    newPwError.value = '密码至少 8 位'
    return
  }
  if (newPassword.value !== confirmPassword.value) {
    confirmPwError.value = '两次输入的密码不一致'
    return
  }
  submitting.value = true
  try {
    await authApi.resetPassword(
      email.value,
      verificationCode.value,
      newPassword.value,
    )
    step.value = 'done'
    ui.pushToast('密码重置成功，请使用新密码登录', 'success')
  } catch (err) {
    const msg = err instanceof Error ? err.message : '重置失败'
    // 验证码错误时回到第一步
    if (/验证码|CODE/i.test(msg)) {
      step.value = 'email'
      codeError.value = msg
      verificationCode.value = ''
    } else {
      ui.pushToast(msg, 'error')
    }
  } finally {
    submitting.value = false
  }
}

function backToStep1() {
  step.value = 'email'
  newPassword.value = ''
  confirmPassword.value = ''
}

function goLogin() {
  router.replace({ path: '/login', query: { email: email.value } })
}
</script>

<template>
  <div class="auth-page">
    <div class="ambient-glow"></div>
    <main class="card">
      <div class="ambient-strip"></div>
      <div class="logo">
        <span class="material-symbols-outlined filled">lock_reset</span>
      </div>
      <h1>找回密码</h1>

      <!-- ===================== 步骤指示器 ===================== -->
      <ol class="steps" :data-step="step">
        <li :class="{ active: step === 'email' || step === 'reset', done: step === 'reset' }">
          <span class="dot">1</span>验证邮箱
        </li>
        <li :class="{ active: step === 'reset' }">
          <span class="dot">2</span>设置新密码
        </li>
      </ol>

      <!-- ===================== Step 1: 邮箱 + 验证码 ===================== -->
      <form v-if="step === 'email'" class="form" @submit.prevent="goStep2">
        <FormField
          v-model="email"
          label="注册邮箱"
          type="email"
          icon="mail"
          leading-icon
          placeholder="your@email.com"
          :error="emailError"
          autocomplete="email"
        />

        <div class="code-field">
          <FormField
            v-model="verificationCode"
            label="邮箱验证码"
            icon="mark_email_read"
            leading-icon
            placeholder="6位数字"
            maxlength="6"
            :error="codeError"
            autocomplete="one-time-code"
          />
          <button
            type="button"
            class="send-code"
            :disabled="
              !emailValid || codeCountdown.remaining.value > 0 || sendingCode
            "
            @click="sendCode"
          >
            <span v-if="sendingCode" class="spinner-mini"></span>
            <span v-else-if="codeCountdown.remaining.value > 0">
              {{ codeCountdown.remaining.value }}s 后重发
            </span>
            <span v-else>发送验证码</span>
          </button>
        </div>

        <button type="submit" class="submit">下一步</button>
      </form>

      <!-- ===================== Step 2: 设置新密码 ===================== -->
      <form v-else-if="step === 'reset'" class="form" @submit.prevent="doReset">
        <div class="email-display">
          <span class="material-symbols-outlined">mail</span>
          {{ email }}
          <button type="button" class="change" @click="backToStep1">修改</button>
        </div>

        <FormField
          v-model="newPassword"
          type="password"
          label="新密码"
          icon="lock"
          leading-icon
          placeholder="8-32位，含大小写字母和数字"
          show-password-toggle
          :error="newPwError"
          autocomplete="new-password"
        />

        <div v-if="newPassword" class="strength-area">
          <div class="strength">
            <div class="strength-bar">
              <div
                class="strength-fill"
                :style="{ width: pwStrengthWidth, background: pwStrengthColor }"
              ></div>
            </div>
            <span :style="{ color: pwStrengthColor }">强度：{{ pwStrengthLabel }}</span>
          </div>
          <ul class="checks">
            <li :class="{ ok: pwChecks.length }">
              <span class="material-symbols-outlined">{{
                pwChecks.length ? 'check_circle' : 'radio_button_unchecked'
              }}</span>≥ 8 位
            </li>
            <li :class="{ ok: pwChecks.upper }">
              <span class="material-symbols-outlined">{{
                pwChecks.upper ? 'check_circle' : 'radio_button_unchecked'
              }}</span>含大写字母
            </li>
            <li :class="{ ok: pwChecks.lower }">
              <span class="material-symbols-outlined">{{
                pwChecks.lower ? 'check_circle' : 'radio_button_unchecked'
              }}</span>含小写字母
            </li>
            <li :class="{ ok: pwChecks.digit }">
              <span class="material-symbols-outlined">{{
                pwChecks.digit ? 'check_circle' : 'radio_button_unchecked'
              }}</span>含数字
            </li>
          </ul>
        </div>

        <FormField
          v-model="confirmPassword"
          type="password"
          label="确认新密码"
          icon="lock"
          leading-icon
          placeholder="再次输入新密码"
          :error="confirmPwError"
          autocomplete="new-password"
        />

        <button type="submit" class="submit" :disabled="submitting">
          <span v-if="submitting" class="spinner"></span>
          {{ submitting ? '重置中…' : '重置密码' }}
        </button>
      </form>

      <!-- ===================== Step 3: 完成 ===================== -->
      <div v-else class="success">
        <div class="success-icon">
          <span class="material-symbols-outlined">check_circle</span>
        </div>
        <h2>密码重置成功！</h2>
        <p>请使用新密码登录您的账号。</p>
        <button class="submit go-login" @click="goLogin">立即登录 →</button>
      </div>

      <router-link v-if="step !== 'done'" to="/login" class="back">← 返回登录</router-link>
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
  max-width: 440px;
  padding: 40px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-3xl);
  box-shadow: var(--shadow-modal);
  text-align: center;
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

.logo {
  width: 64px;
  height: 64px;
  display: grid;
  place-items: center;
  background: var(--bg-hover);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-xl);
  color: var(--brand-primary);
  margin: 0 auto var(--space-4);
}

.logo :deep(.material-symbols-outlined) { font-size: 36px; }

h1 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-4);
}

/* ===================== 步骤指示器 ===================== */
.steps {
  list-style: none;
  margin: 0 0 var(--space-6);
  padding: 0;
  display: flex;
  justify-content: space-between;
  position: relative;
  color: var(--text-disabled);
  font-size: 12px;
}
.steps::before {
  content: '';
  position: absolute;
  top: 14px;
  left: 14px;
  right: 14px;
  height: 2px;
  background: var(--border-base);
  z-index: 0;
}
.steps li {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  flex: 1;
}
.steps .dot {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: var(--bg-card);
  border: 2px solid var(--border-base);
  display: grid;
  place-items: center;
  font-weight: 600;
  color: var(--text-disabled);
  transition: all var(--dur-base);
}
.steps li.active .dot {
  border-color: var(--brand-primary);
  color: var(--brand-primary);
  background: rgba(99, 102, 241, 0.08);
}
.steps li.done .dot {
  background: #22c55e;
  border-color: #22c55e;
  color: #ffffff;
}
.steps li.done {
  color: #22c55e;
}
.steps li.active {
  color: var(--text-primary);
}

.form {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
  text-align: left;
}

.code-field {
  display: flex;
  align-items: flex-end;
  gap: var(--space-2);
}
.code-field :deep(.field) {
  flex: 1;
}
.send-code {
  flex: none;
  height: 48px;
  padding: 0 14px;
  background: var(--bg-hover);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  color: var(--brand-primary);
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
  cursor: pointer;
  transition: all var(--dur-fast);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 116px;
}
.send-code:hover:not(:disabled) {
  background: var(--brand-primary);
  color: #ffffff;
  border-color: var(--brand-primary);
}
.send-code:disabled {
  color: var(--text-disabled);
  cursor: not-allowed;
}
.spinner-mini {
  width: 14px;
  height: 14px;
  border: 2px solid currentColor;
  border-top-color: transparent;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

.email-display {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 14px;
  background: var(--bg-hover);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  font-size: 14px;
  color: var(--text-primary);
}
.email-display .material-symbols-outlined {
  font-size: 18px;
  color: var(--text-secondary);
}
.email-display .change {
  margin-left: auto;
  background: none;
  border: 0;
  color: var(--text-link);
  cursor: pointer;
  font-size: 12px;
}
.email-display .change:hover {
  text-decoration: underline;
}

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
  transition: width 300ms, background 300ms;
}
.strength span {
  font-size: var(--fs-body-sm);
  font-weight: 500;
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

.submit {
  width: 100%;
  height: 48px;
  background: var(--brand-gradient);
  color: #ffffff;
  border-radius: var(--radius-lg);
  font-size: 16px;
  font-weight: 600;
  margin-top: var(--space-2);
  transition: background var(--dur-base), transform var(--dur-fast);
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

.success {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: var(--space-4) 0;
}
.success-icon {
  width: 88px;
  height: 88px;
  border-radius: 50%;
  background: rgba(34, 197, 94, 0.15);
  color: #22c55e;
  display: grid;
  place-items: center;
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
.success h2 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 8px 0 0;
}
.success p {
  font-size: var(--fs-body);
  color: var(--text-secondary);
  margin: 0 0 12px;
}
.go-login {
  margin-top: 0;
}

.back {
  display: inline-block;
  margin-top: var(--space-4);
  color: var(--text-link);
  font-size: var(--fs-body-sm);
}
.back:hover { text-decoration: underline; }

@media (max-width: 480px) {
  .card { padding: 28px 20px; }
  .code-field { flex-direction: column; align-items: stretch; }
  .send-code { width: 100%; }
}
</style>
