<script setup lang="ts">
import { useUiStore } from '../../stores/ui'
import UiIcon from '../../components/UiIcon.vue'

const ui = useUiStore()

const themes = [
  { id: 'dark', label: '深色', desc: '默认深色主题，适合长时间使用' },
  { id: 'light', label: '浅色', desc: '明亮清爽，适合白天使用' },
  { id: 'auto', label: '跟随系统', desc: '根据系统设置自动切换' },
]

const accentColors = [
  { id: 'indigo', color: '#6366F1', name: '靛蓝' },
  { id: 'blue', color: '#3B82F6', name: '蓝色' },
  { id: 'purple', color: '#8B5CF6', name: '紫色' },
  { id: 'green', color: '#22C55E', name: '绿色' },
  { id: 'orange', color: '#F59E0B', name: '橙色' },
]

const codeFonts = ['JetBrains Mono', 'Fira Code', 'SF Mono']

const fontSize = 14
const codeFont = 'JetBrains Mono'
const animations = true
</script>

<template>
  <div class="theme">
    <header class="head">
      <h1>主题外观</h1>
      <p>自定义应用的外观与显示方式</p>
    </header>

    <section class="card">
      <h3>主题模式</h3>
      <div class="themes">
        <button
          v-for="t in themes"
          :key="t.id"
          class="theme-card"
        >
          <div class="thumb" :class="`thumb-${t.id}`">
            <div class="bar"></div>
            <div class="content">
              <div class="line"></div>
              <div class="line short"></div>
            </div>
          </div>
          <strong>{{ t.label }}</strong>
          <span>{{ t.desc }}</span>
        </button>
      </div>
    </section>

    <section class="card">
      <h3>强调色</h3>
      <p class="card-desc">选择你喜欢的强调色，应用中的主按钮与高亮将跟随变化</p>
      <div class="colors">
        <button
          v-for="c in accentColors"
          :key="c.id"
          class="color"
          :class="{ active: c.id === 'indigo' }"
          :style="{ background: c.color }"
          :aria-label="c.name"
        >
          <UiIcon v-if="c.id === 'indigo'" name="check" :size="20" />
        </button>
      </div>
    </section>

    <section class="card">
      <h3>字体</h3>
      <div class="setting-row">
        <div>
          <strong>正文字体大小</strong>
          <p>调整整个应用的文字大小</p>
        </div>
        <div class="slider-wrap">
          <input :value="fontSize" type="range" min="12" max="18" step="1" />
          <span class="value">{{ fontSize }}px</span>
        </div>
      </div>
      <div class="setting-row">
        <div>
          <strong>等宽字体</strong>
          <p>代码块的字体</p>
        </div>
        <select class="select">
          <option v-for="f in codeFonts" :key="f" :value="f">{{ f }}</option>
        </select>
      </div>
    </section>

    <section class="card">
      <h3>动画</h3>
      <label class="switch-row">
        <div>
          <strong>启用动画</strong>
          <p>关闭后页面切换将无过渡动画</p>
        </div>
        <span class="switch" :class="{ on: animations }">
          <span class="knob"></span>
        </span>
      </label>
    </section>
  </div>
</template>

<style scoped>
.theme {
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

.card h3 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 4px;
}

.card-desc {
  font-size: 12px;
  color: var(--text-secondary);
  margin: 0 0 16px;
}

.themes {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-top: 16px;
}

.theme-card {
  padding: 12px;
  background: var(--bg-page);
  border: 2px solid var(--border-base);
  border-radius: var(--radius-lg);
  text-align: center;
  transition: all 200ms;
  cursor: pointer;
}

.theme-card:hover { border-color: var(--border-strong); }

.theme-card strong {
  display: block;
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-top: 12px;
}

.theme-card span {
  display: block;
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 4px;
}

.thumb {
  width: 100%;
  aspect-ratio: 16/9;
  border-radius: var(--radius-md);
  overflow: hidden;
  position: relative;
  padding: 8px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.thumb-dark { background: #12121d; }
.thumb-light { background: #F8F9FB; border: 1px solid #E5E7EB; }
.thumb-auto {
  background: linear-gradient(90deg, #12121d 0%, #12121d 50%, #F8F9FB 50%, #F8F9FB 100%);
}

.thumb .bar {
  height: 6px;
  width: 60%;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 3px;
}

.thumb-light .bar { background: #E5E7EB; }

.thumb .content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
  justify-content: center;
}

.thumb .line {
  height: 4px;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 2px;
  width: 90%;
}

.thumb .line.short { width: 60%; }

.thumb-light .line { background: #D1D5DB; }

.colors {
  display: flex;
  gap: 12px;
  margin-top: 16px;
}

.color {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  color: #FFFFFF;
  transition: all 200ms;
  position: relative;
}

.color:hover { transform: scale(1.1); }

.color.active::after {
  content: '';
  position: absolute;
  inset: -4px;
  border: 2px solid currentColor;
  border-radius: 50%;
}

.setting-row,
.switch-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 0;
  border-bottom: 1px solid var(--border-base);
  margin-top: 16px;
  gap: 16px;
}

.setting-row:last-child,
.switch-row:last-child { border-bottom: none; }

.setting-row strong,
.switch-row strong {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 2px;
}

.setting-row p,
.switch-row p {
  font-size: 12px;
  color: var(--text-secondary);
  margin: 0;
}

.slider-wrap {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 240px;
}

.slider-wrap input {
  flex: 1;
  accent-color: var(--brand-primary);
}

.slider-wrap .value {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-primary);
  min-width: 40px;
  text-align: right;
}

.select {
  height: 36px;
  padding: 0 12px;
  background: var(--bg-page);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-md);
  color: var(--text-primary);
  font-size: 14px;
  cursor: pointer;
  min-width: 180px;
}

.switch {
  position: relative;
  width: 44px;
  height: 24px;
  background: var(--bg-hover);
  border-radius: var(--radius-full);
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
  background: #FFFFFF;
  border-radius: 50%;
  transition: transform 200ms;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2);
}

.switch.on .knob { transform: translateX(20px); }

@media (max-width: 640px) {
  .themes { grid-template-columns: 1fr; }
  .setting-row, .switch-row { flex-direction: column; align-items: flex-start; }
}
</style>
