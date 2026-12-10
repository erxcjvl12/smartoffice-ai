<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUiStore } from '../../stores/ui'
import UiIcon from '../../components/UiIcon.vue'

const router = useRouter()
const ui = useUiStore()

const step = ref(1)
const testing = ref(false)
const testResult = ref<{ ok: boolean; time?: number; msg?: string } | null>(null)

const form = ref({
  name: '',
  provider: 'DeepSeek',
  type: 'chat',
  endpoint: '',
  apiKey: '',
  temperature: 0.7,
  topP: 0.9,
  maxTokens: 4096,
  systemPrompt: '',
})

const providers = ['DeepSeek', '通义', '豆包', '月之暗面', '智谱', 'MiniMax', 'OpenAI', 'Anthropic']
const types = [
  { value: 'chat', label: '通用对话' },
  { value: 'vision', label: '图片理解' },
  { value: 'reasoning', label: '深度推理' },
  { value: 'embedding', label: '向量嵌入' },
]

const canNext = computed(() => {
  if (step.value === 1) return form.value.name && form.value.endpoint && form.value.apiKey
  return testResult.value?.ok
})

async function testConnection(): Promise<void> {
  testing.value = true
  testResult.value = null
  // mock delay
  await new Promise(r => setTimeout(r, 1500))
  const ok = Math.random() > 0.2
  testResult.value = ok
    ? { ok: true, time: 235 }
    : { ok: false, msg: '连接超时，请检查 endpoint 与 API Key' }
  testing.value = false
}

function next(): void {
  if (step.value === 1) {
    if (canNext.value) step.value = 2
    else ui.pushToast('请填写完整信息', 'warning')
  } else if (step.value === 2) {
    if (testResult.value?.ok) step.value = 3
    else ui.pushToast('请先测试连接', 'warning')
  }
}

function back(): void {
  if (step.value > 1) step.value--
  else router.back()
}

function save(): void {
  ui.pushToast('模型已添加', 'success')
  router.push({ name: 'admin-models' })
}
</script>

<template>
  <div class="add-model">
    <header class="head">
      <button class="back" @click="router.push({ name: 'admin-models' })">
        <UiIcon name="arrow_back" :size="18" />
        <span>返回</span>
      </button>
      <h1>添加新模型</h1>
    </header>

    <div class="stepper">
      <div class="step" :class="{ active: step >= 1, done: step > 1 }">
        <span class="num">1</span>
        <span class="label">基本信息</span>
      </div>
      <div class="line" :class="{ done: step > 1 }"></div>
      <div class="step" :class="{ active: step >= 2, done: step > 2 }">
        <span class="num">2</span>
        <span class="label">测试连接</span>
      </div>
      <div class="line" :class="{ done: step > 2 }"></div>
      <div class="step" :class="{ active: step >= 3 }">
        <span class="num">3</span>
        <span class="label">高级配置</span>
      </div>
    </div>

    <div class="form-card">
      <!-- Step 1: 基本信息 -->
      <div v-if="step === 1" class="form-grid">
        <div class="field">
          <label>模型名称 <span class="req">*</span></label>
          <input v-model="form.name" type="text" placeholder="例如：DeepSeek V3" />
        </div>
        <div class="field">
          <label>提供商 <span class="req">*</span></label>
          <select v-model="form.provider">
            <option v-for="p in providers" :key="p" :value="p">{{ p }}</option>
          </select>
        </div>
        <div class="field">
          <label>类型 <span class="req">*</span></label>
          <select v-model="form.type">
            <option v-for="t in types" :key="t.value" :value="t.value">{{ t.label }}</option>
          </select>
        </div>
        <div class="field full">
          <label>API Endpoint <span class="req">*</span></label>
          <input v-model="form.endpoint" type="text" placeholder="https://api.example.com/v1/chat/completions" />
        </div>
        <div class="field full">
          <label>API Key <span class="req">*</span></label>
          <input v-model="form.apiKey" type="password" placeholder="sk-..." />
        </div>
      </div>

      <!-- Step 2: 测试连接 -->
      <div v-if="step === 2" class="test-step">
        <div class="test-summary">
          <h3>{{ form.name }}</h3>
          <p>{{ form.provider }} · {{ types.find(t => t.value === form.type)?.label }}</p>
          <p class="endpoint">{{ form.endpoint }}</p>
        </div>
        <button class="test-btn" :disabled="testing" @click="testConnection">
          <span v-if="testing" class="spinner"></span>
          <UiIcon v-else name="play_arrow" :size="18" />
          <span>{{ testing ? '测试中…' : '测试连接' }}</span>
        </button>
        <div v-if="testResult" class="test-result" :class="{ ok: testResult.ok, fail: !testResult.ok }">
          <UiIcon :name="testResult.ok ? 'check_circle' : 'error'" :size="20" />
          <div>
            <strong>{{ testResult.ok ? '连接成功' : '连接失败' }}</strong>
            <p v-if="testResult.ok">响应时间 {{ testResult.time }}ms，模型已就绪</p>
            <p v-else>{{ testResult.msg }}</p>
          </div>
        </div>
      </div>

      <!-- Step 3: 高级配置 -->
      <div v-if="step === 3" class="form-grid">
        <div class="field">
          <label>温度 (Temperature): {{ form.temperature.toFixed(1) }}</label>
          <input v-model.number="form.temperature" type="range" min="0" max="2" step="0.1" />
        </div>
        <div class="field">
          <label>Top-P: {{ form.topP.toFixed(2) }}</label>
          <input v-model.number="form.topP" type="range" min="0" max="1" step="0.05" />
        </div>
        <div class="field">
          <label>最大 Tokens</label>
          <input v-model.number="form.maxTokens" type="number" min="100" max="200000" />
        </div>
        <div class="field full">
          <label>系统提示词</label>
          <textarea v-model="form.systemPrompt" rows="6" placeholder="你是 SmartOffice AI 的智能助手..."></textarea>
        </div>
      </div>
    </div>

    <footer class="foot">
      <button class="btn-ghost" @click="back">{{ step === 1 ? '取消' : '上一步' }}</button>
      <button v-if="step < 3" class="btn-primary" @click="next">下一步</button>
      <button v-else class="btn-primary" @click="save">保存</button>
    </footer>
  </div>
</template>

<style scoped>
.add-model { display: flex; flex-direction: column; gap: 24px; max-width: 720px; }

.head { display: flex; align-items: center; gap: 16px; }
.back {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 6px 10px;
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  font-size: 13px;
}
.back:hover { background: var(--bg-hover); color: var(--text-primary); }

.head h1 { font-size: 22px; font-weight: 600; color: var(--text-primary); margin: 0; }

.stepper {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 24px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
}

.step {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--text-disabled);
  transition: color 200ms;
}

.step .num {
  width: 28px;
  height: 28px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: var(--bg-hover);
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 600;
  transition: all 200ms;
}

.step.active { color: var(--text-primary); }
.step.active .num { background: var(--brand-primary); color: #FFFFFF; }
.step.done .num { background: #22C55E; color: #FFFFFF; }

.step .label { font-size: 13px; font-weight: 500; }

.line {
  flex: 1;
  height: 1px;
  background: var(--border-base);
  transition: background 200ms;
}

.line.done { background: #22C55E; }

.form-card {
  padding: 24px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  min-height: 300px;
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

.req { color: var(--text-error); }

.field input,
.field select,
.field textarea {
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
.field select:focus,
.field textarea:focus {
  outline: none;
  border-color: var(--brand-primary);
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

.field input[type='range'] {
  padding: 0;
  accent-color: var(--brand-primary);
}

.test-step {
  display: flex;
  flex-direction: column;
  gap: 16px;
  align-items: center;
  padding: 24px;
}

.test-summary {
  width: 100%;
  padding: 16px;
  background: var(--bg-page);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-md);
}

.test-summary h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 4px;
}

.test-summary p {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 4px 0;
}

.test-summary .endpoint {
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--text-disabled);
  word-break: break-all;
}

.test-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 10px 24px;
  background: var(--brand-primary);
  color: #FFFFFF;
  border-radius: var(--radius-lg);
  font-size: 14px;
  font-weight: 500;
  transition: all 200ms;
}

.test-btn:hover:not(:disabled) { background: #4F46E5; }
.test-btn:disabled { opacity: 0.6; cursor: wait; }

.spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: #FFFFFF;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.test-result {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  padding: 16px;
  border-radius: var(--radius-md);
  font-size: 14px;
}

.test-result.ok {
  background: rgba(34, 197, 94, 0.1);
  color: #15803D;
  border: 1px solid rgba(34, 197, 94, 0.3);
}

.test-result.fail {
  background: rgba(239, 68, 68, 0.1);
  color: #B91C1C;
  border: 1px solid rgba(239, 68, 68, 0.3);
}

.test-result strong { font-weight: 600; }
.test-result p { margin: 4px 0 0; font-size: 13px; opacity: 0.85; }

.foot {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.btn-ghost,
.btn-primary {
  padding: 10px 24px;
  border-radius: var(--radius-lg);
  font-size: 14px;
  font-weight: 500;
  transition: all 200ms;
}

.btn-ghost {
  background: var(--bg-card);
  color: var(--text-primary);
  border: 1px solid var(--border-base);
}

.btn-ghost:hover { background: var(--bg-hover); }

.btn-primary {
  background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
  color: #FFFFFF;
  box-shadow: 0 2px 6px rgba(99, 102, 241, 0.25);
}

.btn-primary:hover { transform: translateY(-1px); }

@keyframes spin { to { transform: rotate(360deg); } }
</style>
