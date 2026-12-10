<script setup lang="ts">
import { ref, computed } from 'vue'
import UiIcon from '../../components/UiIcon.vue'

type Range = '7d' | '30d' | '90d'

const range = ref<Range>('30d')
const days = computed(() => {
  const n = range.value === '7d' ? 7 : range.value === '30d' ? 30 : 90
  return Array.from({ length: n }, (_, i) => ({
    calls: 100 + Math.round(Math.sin(i / 3) * 60 + Math.random() * 40),
  }))
})

const maxCalls = computed(() => Math.max(...days.value.map(d => d.calls), 1))

const kpis = computed(() => [
  {
    label: '今日调用',
    value: '128',
    icon: 'forum',
    bg: 'rgba(99, 102, 241, 0.1)',
    color: '#6366F1',
    delta: 12,
  },
  {
    label: '今日 Tokens',
    value: '42,800',
    icon: 'token',
    bg: 'rgba(139, 92, 246, 0.1)',
    color: '#8B5CF6',
    delta: 8,
  },
  {
    label: '今日费用',
    value: '¥ 0.42',
    icon: 'payments',
    bg: 'rgba(34, 197, 94, 0.1)',
    color: '#22C55E',
    delta: -3,
  },
  {
    label: '配额余量',
    value: '71%',
    icon: 'donut_large',
    bg: 'rgba(245, 158, 11, 0.1)',
    color: '#F59E0B',
    delta: 0,
  },
])

const distribution = [
  { name: 'DeepSeek V3', value: 45, color: '#6366F1' },
  { name: 'GPT-4o', value: 28, color: '#22C55E' },
  { name: 'Claude 3.5', value: 18, color: '#F59E0B' },
  { name: 'Gemini Pro', value: 9, color: '#8B5CF6' },
]

const detail = [
  { date: '07-15', model: 'DeepSeek V3', calls: 86, in: '12.4K', out: '8.1K', cost: '¥ 0.18', pct: 45 },
  { date: '07-15', model: 'GPT-4o', calls: 24, in: '3.6K', out: '2.2K', cost: '¥ 0.16', pct: 28 },
  { date: '07-14', model: 'Claude 3.5', calls: 18, in: '2.8K', out: '1.9K', cost: '¥ 0.08', pct: 18 },
  { date: '07-13', model: 'Gemini Pro', calls: 12, in: '1.5K', out: '1.1K', cost: '¥ 0.04', pct: 9 },
]

function buildPath(): string {
  const w = 600
  const h = 180
  const step = w / (days.value.length - 1)
  return days.value
    .map((d, i) => `${i === 0 ? 'M' : 'L'} ${i * step} ${h - (d.calls / maxCalls.value) * h}`)
    .join(' ')
}

function buildAreaPath(): string {
  const w = 600
  const h = 180
  const step = w / (days.value.length - 1)
  const line = days.value
    .map((d, i) => `${i === 0 ? 'M' : 'L'} ${i * step} ${h - (d.calls / maxCalls.value) * h}`)
    .join(' ')
  return `${line} L ${w} ${h} L 0 ${h} Z`
}

function polarToCartesian(cx: number, cy: number, r: number, angleDeg: number): { x: number; y: number } {
  const a = ((angleDeg - 90) * Math.PI) / 180
  return { x: cx + r * Math.cos(a), y: cy + r * Math.sin(a) }
}

function arcPath(cx: number, cy: number, r: number, startAngle: number, endAngle: number): string {
  const start = polarToCartesian(cx, cy, r, endAngle)
  const end = polarToCartesian(cx, cy, r, startAngle)
  const largeArc = endAngle - startAngle <= 180 ? '0' : '1'
  return `M ${cx} ${cy} L ${start.x} ${start.y} A ${r} ${r} 0 ${largeArc} 0 ${end.x} ${end.y} Z`
}

function getArcPath(value: number, index: number): string {
  const prev = distribution
    .slice(0, index)
    .reduce((sum, d) => sum + d.value, 0)
  const startAngle = (prev / 100) * 360 - 90
  const endAngle = ((prev + value) / 100) * 360 - 90
  return arcPath(100, 100, 80, startAngle, endAngle)
}
</script>

<template>
  <div class="usage">
    <header class="head">
      <div>
        <h1>我的用量</h1>
        <p>查看你的调用、Token 消耗与费用趋势</p>
      </div>
      <div class="range">
        <button
          v-for="r in (['7d', '30d', '90d'] as Range[])"
          :key="r"
          :class="{ active: range === r }"
          @click="range = r"
        >
          {{ r === '7d' ? '7天' : r === '30d' ? '30天' : '90天' }}
        </button>
      </div>
    </header>

    <div class="kpis">
      <div v-for="k in kpis" :key="k.label" class="kpi">
        <div class="kpi-icon" :style="{ background: k.bg, color: k.color }">
          <UiIcon :name="k.icon" :size="20" />
        </div>
        <div class="kpi-info">
          <div class="kpi-label">{{ k.label }}</div>
          <div class="kpi-value">{{ k.value }}</div>
          <div v-if="k.delta !== 0" class="kpi-delta" :class="k.delta > 0 ? 'up' : 'down'">
            <UiIcon :name="k.delta > 0 ? 'trending_up' : 'trending_down'" :size="14" />
            <span>{{ Math.abs(k.delta) }}% 较昨日</span>
          </div>
        </div>
      </div>
    </div>

    <div class="charts">
      <div class="chart-card">
        <h3>调用趋势（{{ days.length }} 天）</h3>
        <div class="chart-body">
          <svg viewBox="0 0 600 200" preserveAspectRatio="none" class="chart-svg">
            <defs>
              <linearGradient id="usageArea" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#6366F1" stop-opacity="0.4" />
                <stop offset="100%" stop-color="#6366F1" stop-opacity="0" />
              </linearGradient>
            </defs>
            <line v-for="i in 4" :key="i" x1="0" :y1="i * 45" x2="600" :y2="i * 45" stroke="#2D2D44" stroke-dasharray="2 2" />
            <path :d="buildAreaPath()" fill="url(#usageArea)" />
            <path :d="buildPath()" fill="none" stroke="#6366F1" stroke-width="2" />
            <circle
              v-for="(d, i) in days"
              :key="i"
              :cx="i * (600 / (days.length - 1))"
              :cy="180 - (d.calls / maxCalls) * 180"
              r="2"
              fill="#6366F1"
            />
          </svg>
        </div>
      </div>

      <div class="chart-card pie">
        <h3>模型调用分布</h3>
        <div class="pie-wrap">
          <svg viewBox="0 0 200 200" class="pie-svg">
            <path
              v-for="(d, i) in distribution"
              :key="i"
              :d="getArcPath(d.value, i)"
              :fill="d.color"
            />
            <circle cx="100" cy="100" r="50" fill="var(--bg-card)" />
          </svg>
          <ul class="legend">
            <li v-for="d in distribution" :key="d.name">
              <span class="dot" :style="{ background: d.color }"></span>
              <span class="l-name">{{ d.name }}</span>
              <span class="l-val">{{ d.value }}%</span>
            </li>
          </ul>
        </div>
      </div>
    </div>

    <div class="detail-card">
      <h3>近期明细</h3>
      <table>
        <thead>
          <tr>
            <th>日期</th>
            <th>模型</th>
            <th class="num">调用次数</th>
            <th class="num">输入 Tokens</th>
            <th class="num">输出 Tokens</th>
            <th class="num">费用</th>
            <th>占比</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="d in detail" :key="d.model">
            <td>{{ d.date }}</td>
            <td><strong>{{ d.model }}</strong></td>
            <td class="num">{{ d.calls }}</td>
            <td class="num">{{ d.in }}</td>
            <td class="num">{{ d.out }}</td>
            <td class="num">{{ d.cost }}</td>
            <td>
              <div class="pct-bar">
                <div class="fill" :style="{ width: d.pct + '%' }"></div>
                <span>{{ d.pct }}%</span>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.usage {
  max-width: 1100px;
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
}

.head {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  flex-wrap: wrap;
  gap: var(--space-4);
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
  margin: 4px 0 0;
}

.range {
  display: inline-flex;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-md);
  padding: 4px;
  gap: 2px;
}

.range button {
  padding: 6px 14px;
  font-size: 13px;
  color: var(--text-secondary);
  border-radius: var(--radius-sm);
  transition: all 150ms;
}

.range button:hover {
  color: var(--text-primary);
}

.range button.active {
  background: var(--brand-primary);
  color: #fff;
}

.kpis {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: var(--space-4);
}

.kpi {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-5);
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
}

.kpi-icon {
  width: 40px;
  height: 40px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-md);
  flex: none;
}

.kpi-label {
  font-size: 12px;
  color: var(--text-secondary);
}

.kpi-value {
  font-size: 28px;
  font-weight: 700;
  line-height: 1.2;
  color: var(--text-primary);
  letter-spacing: -0.02em;
}

.kpi-delta {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  font-size: 12px;
  margin-top: 2px;
}

.kpi-delta.up { color: var(--text-success); }
.kpi-delta.down { color: var(--text-error); }

.charts {
  display: grid;
  grid-template-columns: 1.6fr 1fr;
  gap: var(--space-4);
}

@media (max-width: 900px) {
  .charts { grid-template-columns: 1fr; }
}

.chart-card {
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  padding: var(--space-5);
}

.chart-card h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-3);
}

.chart-body {
  width: 100%;
  height: 200px;
}

.chart-svg {
  width: 100%;
  height: 100%;
}

.pie-wrap {
  display: flex;
  align-items: center;
  gap: var(--space-4);
}

.pie-svg {
  width: 160px;
  height: 160px;
  flex: none;
}

.legend {
  list-style: none;
  margin: 0;
  padding: 0;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.legend li {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: 13px;
  color: var(--text-secondary);
}

.legend .dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex: none;
}

.legend .l-name { flex: 1; }
.legend .l-val { color: var(--text-primary); font-weight: 600; }

.detail-card {
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  padding: var(--space-5);
}

.detail-card h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-3);
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

th, td {
  text-align: left;
  padding: 10px 12px;
  border-bottom: 1px solid var(--border-base);
  color: var(--text-secondary);
}

th {
  font-weight: 500;
  color: var(--text-disabled);
  font-size: 12px;
}

td.num, th.num {
  text-align: right;
  font-variant-numeric: tabular-nums;
}

td strong {
  color: var(--text-primary);
  font-weight: 500;
}

.pct-bar {
  position: relative;
  width: 100%;
  height: 8px;
  background: var(--bg-hover);
  border-radius: var(--radius-full);
  overflow: hidden;
  display: flex;
  align-items: center;
}

.pct-bar .fill {
  position: absolute;
  inset: 0;
  background: var(--brand-gradient);
  border-radius: var(--radius-full);
}

.pct-bar span {
  position: relative;
  margin-left: auto;
  padding-right: 8px;
  font-size: 12px;
  color: var(--text-primary);
  font-weight: 500;
}
</style>
