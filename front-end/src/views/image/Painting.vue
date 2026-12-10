<script setup lang="ts">
import { ref, computed } from 'vue'
import { useUiStore } from '../../stores/ui'
import UiIcon from '../../components/UiIcon.vue'

const ui = useUiStore()

const prompt = ref('一位身穿汉服的未来少女在霓虹都市的屋顶俯瞰城市，赛博朋克风格')
const negativePrompt = ref('')
const style = ref('写实')
const size = ref('1024×1024')
const count = ref(2)
const seed = ref(-1)
const guidance = ref(7.5)
const advancedOpen = ref(false)
const generating = ref(false)
const progress = ref(0)
const showResult = ref(false)
const mainImage = ref<string>('')

const styles = [
  { name: '写实', icon: 'photo_camera' },
  { name: '动漫', icon: 'auto_awesome' },
  { name: '油画', icon: 'palette' },
  { name: '水彩', icon: 'water_drop' },
  { name: '素描', icon: 'gesture' },
  { name: '赛博朋克', icon: 'memory' },
]

const sizes = ['1024×1024', '1024×1792', '1792×1024', '1536×1536']

const history = ref([
  'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cyberpunk%20city%20night&image_size=square',
  'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=oil%20painting%20mountains&image_size=square',
  'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=anime%20girl%20portrait&image_size=square',
  'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=watercolor%20flowers&image_size=square',
  'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=sketch%20cat&image_size=square',
  'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=futuristic%20robot&image_size=square',
])

const variants = computed(() =>
  Array.from({ length: Math.max(1, count.value) }, (_, i) =>
    `https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=${encodeURIComponent(prompt.value + ' variant ' + i)}&image_size=square`
  )
)

const canGenerate = computed(() => prompt.value.trim().length > 0 && !generating.value)

function incCount(): void {
  if (count.value < 4) count.value++
}
function decCount(): void {
  if (count.value > 1) count.value--
}

async function generate(): Promise<void> {
  if (!canGenerate.value) return
  generating.value = true
  showResult.value = false
  progress.value = 0
  ui.pushToast('开始生成…', 'info')

  // 模拟进度
  const interval = setInterval(() => {
    progress.value += Math.random() * 12 + 4
    if (progress.value >= 100) {
      progress.value = 100
      clearInterval(interval)
      mainImage.value = `https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=${encodeURIComponent(prompt.value)}&image_size=square_hd`
      generating.value = false
      showResult.value = true
      ui.pushToast('生成完成 ✓', 'success')
    }
  }, 400)
}

function download(): void {
  ui.pushToast('图片已保存到下载目录', 'success')
}

function regenerate(): void {
  void generate()
}

function useInChat(): void {
  ui.pushToast('已应用到当前对话', 'success')
}
</script>

<template>
  <div class="painting">
    <!-- 左侧表单 -->
    <aside class="form-pane">
      <header class="pane-head">
        <h1>AI 绘画</h1>
        <p>用文字描述你想要的画面</p>
      </header>

      <div class="form-body">
        <div class="field">
          <label>提示词</label>
          <textarea
            v-model="prompt"
            rows="4"
            placeholder="描述你想要的图片..."
          ></textarea>
        </div>

        <div class="field">
          <label>风格</label>
          <div class="grid grid-3">
            <button
              v-for="s in styles"
              :key="s.name"
              class="chip"
              :class="{ active: style === s.name }"
              @click="style = s.name"
            >
              <UiIcon :name="s.icon" :size="20" />
              <span>{{ s.name }}</span>
            </button>
          </div>
        </div>

        <div class="field">
          <label>尺寸</label>
          <div class="grid grid-2">
            <button
              v-for="sz in sizes"
              :key="sz"
              class="chip"
              :class="{ active: size === sz }"
              @click="size = sz"
            >
              <UiIcon name="aspect_ratio" :size="16" />
              <span>{{ sz }}</span>
            </button>
          </div>
        </div>

        <div class="field">
          <label>数量</label>
          <div class="stepper">
            <button @click="decCount" :disabled="count <= 1">−</button>
            <span class="value">{{ count }}</span>
            <button @click="incCount" :disabled="count >= 4">+</button>
          </div>
        </div>

        <button class="advanced" @click="advancedOpen = !advancedOpen">
          <UiIcon name="tune" :size="16" />
          <span>高级设置</span>
          <UiIcon :name="advancedOpen ? 'expand_less' : 'expand_more'" :size="16" />
        </button>

        <div v-if="advancedOpen" class="advanced-body">
          <div class="field">
            <label>负向提示词</label>
            <textarea v-model="negativePrompt" rows="2" placeholder="不希望出现的元素..."></textarea>
          </div>
          <div class="field">
            <label>种子 (Seed)</label>
            <input v-model.number="seed" type="number" placeholder="-1 表示随机" />
          </div>
          <div class="field">
            <label>引导系数: {{ guidance.toFixed(1) }}</label>
            <input v-model.number="guidance" type="range" min="1" max="20" step="0.5" />
          </div>
        </div>

        <button class="generate-btn" :disabled="!canGenerate" @click="generate">
          <UiIcon name="auto_awesome" :size="18" />
          <span>开始生成</span>
        </button>
      </div>
    </aside>

    <!-- 右侧结果 -->
    <section class="result-pane">
      <!-- 生成中 -->
      <div v-if="generating" class="state generating">
        <div class="gen-grid">
          <div v-for="i in 4" :key="i" class="skeleton-card"></div>
        </div>
        <div class="gen-status">
          <div class="spinner"></div>
          <h3>AI 正在创作…</h3>
          <div class="progress">
            <div class="bar" :style="{ width: progress + '%' }"></div>
          </div>
          <span class="pct">{{ Math.floor(progress) }}%</span>
        </div>
      </div>

      <!-- 完成 -->
      <div v-else-if="showResult" class="state done">
        <div class="main-image">
          <img :src="mainImage" alt="主图" />
        </div>
        <div class="variants">
          <img
            v-for="(v, i) in variants"
            :key="i"
            :src="v"
            class="variant"
            :alt="`变体 ${i + 1}`"
          />
        </div>
        <div class="result-actions">
          <button class="btn-ghost" @click="regenerate">
            <UiIcon name="refresh" :size="16" /><span>重新生成</span>
          </button>
          <button class="btn-ghost" @click="useInChat">
            <UiIcon name="forum" :size="16" /><span>应用到对话</span>
          </button>
          <button class="btn-primary" @click="download">
            <UiIcon name="download" :size="16" /><span>下载</span>
          </button>
        </div>
      </div>

      <!-- 历史 -->
      <div v-else class="state history">
        <h2>历史创作</h2>
        <p class="hint">你之前生成的图片</p>
        <div class="hist-grid">
          <div v-for="(url, i) in history" :key="i" class="hist-item">
            <img :src="url" :alt="`历史 ${i + 1}`" />
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.painting {
  display: grid;
  grid-template-columns: 360px 1fr;
  height: 100%;
  background: var(--bg-page);
  overflow: hidden;
}

.form-pane {
  border-right: 1px solid var(--border-base);
  background: var(--bg-card);
  overflow-y: auto;
  display: flex;
  flex-direction: column;
}

.pane-head {
  padding: 24px 24px 0;
}

.pane-head h1 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 4px;
}

.pane-head p {
  font-size: 12px;
  color: var(--text-secondary);
  margin: 0;
}

.form-body {
  padding: 16px 24px 24px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  flex: 1;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.field label {
  font-size: 12px;
  font-weight: 500;
  color: var(--text-secondary);
}

.field textarea,
.field input[type='number'] {
  width: 100%;
  padding: 10px 12px;
  background: var(--bg-page);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  font-size: 14px;
  color: var(--text-primary);
  font-family: inherit;
  resize: vertical;
  transition: border-color 200ms, box-shadow 200ms;
}

.field textarea:focus,
.field input[type='number']:focus {
  outline: none;
  border-color: var(--brand-primary);
  box-shadow: var(--shadow-focus);
}

.field textarea::placeholder,
.field input::placeholder {
  color: var(--text-disabled);
}

.grid {
  display: grid;
  gap: 8px;
}

.grid-2 { grid-template-columns: repeat(2, 1fr); }
.grid-3 { grid-template-columns: repeat(3, 1fr); }

.chip {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-direction: column;
  gap: 4px;
  padding: 12px 8px;
  background: var(--bg-page);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  font-size: 12px;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 200ms;
}

.chip:hover {
  background: var(--bg-hover);
  border-color: var(--border-strong);
  color: var(--text-primary);
}

.chip.active {
  background: var(--bg-brand-soft);
  border-color: var(--brand-primary);
  color: var(--brand-primary);
}

.chip.grid-3 {
  flex-direction: column;
}

.stepper {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  padding: 4px 12px;
  background: var(--bg-page);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  width: fit-content;
}

.stepper button {
  width: 24px;
  height: 24px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-sm);
  color: var(--text-primary);
  font-size: 16px;
  font-weight: 600;
  transition: background 200ms;
}

.stepper button:not(:disabled):hover {
  background: var(--bg-hover);
}

.stepper button:disabled {
  color: var(--text-disabled);
  cursor: not-allowed;
}

.value {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
  min-width: 24px;
  text-align: center;
}

.advanced {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 0;
  font-size: 12px;
  color: var(--text-secondary);
  text-align: left;
  transition: color 200ms;
}

.advanced:hover { color: var(--text-primary); }

.advanced-body {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 12px;
  background: var(--bg-page);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
}

.advanced-body input[type='range'] {
  width: 100%;
  accent-color: var(--brand-primary);
}

.generate-btn {
  margin-top: auto;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  width: 100%;
  height: 48px;
  background: var(--brand-gradient);
  color: #FFFFFF;
  border-radius: var(--radius-lg);
  font-size: 14px;
  font-weight: 500;
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.35);
  transition: all 200ms;
}

.generate-btn:hover:not(:disabled) {
  background: var(--brand-gradient-hover);
  transform: translateY(-1px);
}

.generate-btn:disabled {
  background: var(--bg-hover);
  color: var(--text-disabled);
  cursor: not-allowed;
  box-shadow: none;
}

/* 右侧结果区 */
.result-pane {
  overflow-y: auto;
  padding: 32px;
}

.state {
  width: 100%;
  max-width: 800px;
  margin: 0 auto;
}

.generating {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
  position: relative;
}

.gen-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
  width: 320px;
  position: absolute;
  opacity: 0.3;
  filter: blur(8px);
}

.skeleton-card {
  aspect-ratio: 1;
  background: var(--bg-hover);
  border-radius: var(--radius-lg);
  animation: pulse 1.4s ease-in-out infinite;
}

.gen-status {
  position: relative;
  text-align: center;
  z-index: 2;
}

.spinner {
  width: 48px;
  height: 48px;
  border: 3px solid var(--border-base);
  border-top-color: var(--brand-primary);
  border-radius: 50%;
  margin: 0 auto 16px;
  animation: spin 0.8s linear infinite;
}

.gen-status h3 {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 16px;
}

.progress {
  width: 240px;
  height: 6px;
  background: var(--bg-hover);
  border-radius: var(--radius-full);
  overflow: hidden;
  margin: 0 auto 8px;
}

.bar {
  height: 100%;
  background: var(--brand-gradient);
  transition: width 200ms ease-out;
}

.pct {
  font-size: 14px;
  font-weight: 600;
  color: var(--brand-primary);
  font-variant-numeric: tabular-nums;
}

.done {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.main-image {
  width: 100%;
  aspect-ratio: 1;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-xl);
  overflow: hidden;
}

.main-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.variants {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}

.variant {
  aspect-ratio: 1;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  cursor: pointer;
  transition: transform 200ms, border-color 200ms;
}

.variant img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: var(--radius-lg);
}

.variant:hover {
  transform: scale(1.02);
  border-color: var(--brand-primary);
}

.result-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.btn-ghost,
.btn-primary {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 10px 16px;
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

.btn-ghost:hover {
  background: var(--bg-hover);
  border-color: var(--border-strong);
}

.btn-primary {
  background: var(--brand-gradient);
  color: #FFFFFF;
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.35);
}

.btn-primary:hover {
  background: var(--brand-gradient-hover);
}

.history h2 {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 4px;
}

.history .hint {
  font-size: 12px;
  color: var(--text-secondary);
  margin: 0 0 20px;
}

.hist-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.hist-item {
  aspect-ratio: 1;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  overflow: hidden;
  cursor: pointer;
  transition: transform 200ms, border-color 200ms;
}

.hist-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.hist-item:hover {
  transform: translateY(-2px);
  border-color: var(--brand-primary);
}

@keyframes pulse {
  0%, 100% { opacity: 0.6; }
  50% { opacity: 1; }
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

@media (max-width: 900px) {
  .painting {
    grid-template-columns: 1fr;
  }
  .form-pane {
    border-right: none;
    border-bottom: 1px solid var(--border-base);
  }
  .variants {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
