<script setup lang="ts">
import { ref, computed } from 'vue'
import UiIcon from '../../components/UiIcon.vue'

const range = ref('30d')

interface Kpi {
  label: string
  value: string
  delta: number
  icon: string
  color: string
  bg: string
}

const kpis = ref<Kpi[]>([
  { label: '本月调用次数', value: '1,284,392', delta: 12.4, icon: 'bolt', color: '#6366F1', bg: 'rgba(99, 102, 241, 0.1)' },
  { label: '消耗金额', value: '¥8,426.50', delta: 8.7, icon: 'payments', color: '#22C55E', bg: 'rgba(34, 197, 94, 0.1)' },
  { label: '活跃用户', value: '4,128', delta: -2.1, icon: 'people', color: '#F59E0B', bg: 'rgba(245, 158, 11, 0.1)' },
])

// mock 30 天数据
const days = Array.from({ length: 30 }, (_, i) => ({
  day: i + 1,
  calls: Math.floor(30000 + Math.random() * 30000 + Math.sin(i / 3) * 10000),
  cost: Math.random() * 300 + 200,
}))

const maxCalls = computed(() => Math.max(...days.value.map(d => d.calls)))

function buildPath(): string {
  const w = 600
  const h = 180
  const step = w / (days.value.length - 1)
  return days.value
    .map((d, i) => {
      const x = i * step
      const y = h - (d.calls / maxCalls.value) * h
      return `${i === 0 ? 'M' : 'L'} ${x.toFixed(1)} ${y.toFixed(1)}`
    })
    .join(' ')
}

function buildAreaPath(): string {
  return `${buildPath()} L 600 180 L 0 180 Z`
}

const distribution = ref([
  { name: 'DeepSeek V3', value: 42, color: '#3B82F6' },
  { name: '通义千问 Max', value: 24, color: '#8B5CF6' },
  { name: '豆包 Lite', value: 18, color: '#F59E0B' },
  { name: 'Kimi K2.6', value: 10, color: '#22C55E' },
  { name: '其他', value: 6, color: '#6B7280' },
])

const total = computed(() => distribution.value.reduce((s, d) => s + d.value, 0))

let cumulative = 0
function getArcPath(value: number): string {
  const r = 60
  const cx = 100
  const cy = 100
  const startAngle = (cumulative / total.value) * Math.PI * 2 - Math.PI / 2
  cumulative += value
  const endAngle = (cumulative / total.value) * Math.PI * 2 - Math.PI / 2
  const x1 = cx + r * Math.cos(startAngle)
  const y1 = cy + r * Math.sin(startAngle)
  const x2 = cx + r * Math.cos(endAngle)
  const y2 = cy + r * Math.sin(endAngle)
  const largeArc = endAngle - startAngle > Math.PI ? 1 : 0
  return `M ${cx} ${cy} L ${x1} ${y1} A ${r} ${r} 0 ${largeArc} 1 ${x2} ${y2} Z`
}

const detail = ref([
  { model: 'DeepSeek V3', calls: '539,440', in: '2.4M', out: '8.7M', cost: '¥3,540', pct: 42 },
  { model: '通义千问 Max', calls: '308,254', in: '1.6M', out: '5.2M', cost: '¥2,022', pct: 24 },
  { model: '豆包 Lite', calls: '231,191', in: '0.8M', out: '2.9M', cost: '¥1,517', pct: 18 },
  { model: 'Kimi K2.6', calls: '128,439', in: '0.5M', out: '1.8M', cost: '¥843', pct: 10 },
  { model: '其他', calls: '77,068', in: '0.3M', out: '1.1M', cost: '¥504', pct: 6 },
])
</script>

<template>
  <div class="usage">
    <header class="head">
      <div>
        <h1>用量统计</h1>
        <p>查看平台整体调用与费用趋势</p>
      </div>
      <div class="range">
        <button v-for="r in ['7d', '30d', '90d']" :key="r" :class="{ active: range === r }" @click="range = r">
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
          <div class="kpi-delta" :class="k.delta > 0 ? 'up' : 'down'">
            <UiIcon :name="k.delta > 0 ? 'trending_up' : 'trending_down'" :size="14" />
            <span>{{ Math.abs(k.delta) }}% 较上月</span>
          </div>
        </div>
      </div>
    </div>

    <div class="charts">
      <div class="chart-card line-chart">
        <h3>调用趋势（{{ days.length }} 天）</h3>
        <div class="chart-body">
          <svg viewBox="0 0 600 200" preserveAspectRatio="none" class="chart-svg">
            <defs>
              <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#6366F1" stop-opacity="0.4" />
                <stop offset="100%" stop-color="#6366F1" stop-opacity="0" />
              </linearGradient>
            </defs>
            <!-- 网格线 -->
            <line v-for="i in 4" :key="i" x1="0" :y1="i * 45" x2="600" :y2="i * 45" stroke="#E5E7EB" stroke-dasharray="2 2" />
            <!-- 区域 -->
            <path :d="buildAreaPath()" fill="url(#areaGrad)" />
            <!-- 折线 -->
            <path :d="buildPath()" fill="none" stroke="#6366F1" stroke-width="2" />
            <!-- 数据点 -->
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

      <div class="chart-card pie-chart">
        <h3>模型调用分布</h3>
        <div class="pie-wrap">
          <svg viewBox="0 0 200 200" class="pie-svg">
            <path
              v-for="(d, i) in distribution"
              :key="i"
              :d="getArcPath(d.value)"
              :fill="d.color"
            />
            <circle cx="100" cy="100" r="40" fill="var(--bg-card)" />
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
      <h3>模型详细用量</h3>
      <table>
        <thead>
          <tr>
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
.usage { display: flex; flex-direction: column; gap: 20px; }

.head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.head h1 {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 4px;
}

.head p {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 0;
}

.range {
  display: flex;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-md);
  padding: 2px;
}

.range button {
  padding: 6px 14px;
  font-size: 13px;
  color: var(--text-secondary);
  border-radius: var(--radius-sm);
  transition: all 200ms;
}

.range button.active {
  background: var(--brand-primary);
  color: #FFFFFF;
}

.kpis {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.kpi {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
}

.kpi-icon {
  width: 48px;
  height: 48px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-md);
  flex: none;
}

.kpi-info { flex: 1; }

.kpi-label {
  font-size: 12px;
  color: var(--text-secondary);
  margin-bottom: 4px;
}

.kpi-value {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.2;
  margin-bottom: 4px;
  font-variant-numeric: tabular-nums;
}

.kpi-delta {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  font-size: 12px;
}

.kpi-delta.up { color: #22C55E; }
.kpi-delta.down { color: #EF4444; }

.charts {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 16px;
}

.chart-card {
  padding: 20px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
}

.chart-card h3 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 16px;
}

.chart-body {
  height: 200px;
}

.chart-svg {
  width: 100%;
  height: 100%;
}

.pie-wrap {
  display: flex;
  align-items: center;
  gap: 20px;
}

.pie-svg {
  width: 160px;
  height: 160px;
  flex: none;
}

.legend {
  list-style: none;
  padding: 0;
  margin: 0;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.legend li {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
}

.legend .dot {
  width: 10px;
  height: 10px;
  border-radius: 2px;
}

.legend .l-name { color: var(--text-primary); flex: 1; }
.legend .l-val { color: var(--text-secondary); font-weight: 500; }

.detail-card {
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.detail-card h3 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-base);
}

table {
  width: 100%;
  border-collapse: collapse;
}

th, td {
  text-align: left;
  padding: 12px 20px;
  font-size: 13px;
  border-bottom: 1px solid var(--border-base);
}

th {
  background: var(--bg-hover);
  color: var(--text-secondary);
  font-weight: 500;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

tr:last-child td { border-bottom: none; }
tr:hover { background: var(--bg-hover); }

.num { font-variant-numeric: tabular-nums; }

.pct-bar {
  position: relative;
  display: flex;
  align-items: center;
  gap: 8px;
  height: 6px;
  background: var(--bg-hover);
  border-radius: var(--radius-full);
  overflow: hidden;
}

.pct-bar .fill {
  position: absolute;
  left: 0;
  top: 0;
  height: 100%;
  background: linear-gradient(90deg, #6366F1 0%, #8B5CF6 100%);
}

.pct-bar span {
  position: relative;
  z-index: 1;
  font-size: 11px;
  color: var(--text-primary);
  font-weight: 500;
  margin-left: auto;
  padding-right: 4px;
}

@media (max-width: 1024px) {
  .charts { grid-template-columns: 1fr; }
  .kpis { grid-template-columns: 1fr; }
}
</style>
