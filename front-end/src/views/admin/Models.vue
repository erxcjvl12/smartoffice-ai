<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useModelStore } from '../../stores/model'
import { useUiStore } from '../../stores/ui'
import UiIcon from '../../components/UiIcon.vue'

const router = useRouter()
const model = useModelStore()
const ui = useUiStore()

const search = ref('')
const typeFilter = ref('all')
const statusFilter = ref('all')

interface Row {
  id: string
  name: string
  provider: string
  providerColor: string
  type: string
  status: 'online' | 'offline' | 'alert'
  qps: number
  price: string
  context: string
}

const rows = ref<Row[]>([
  { id: 'm1', name: 'DeepSeek V3', provider: 'DeepSeek', providerColor: '#3B82F6', type: 'chat', status: 'online', qps: 1240, price: '¥0.0014/1K', context: '64K' },
  { id: 'm2', name: '通义千问 Max', provider: '通义', providerColor: '#8B5CF6', type: 'chat', status: 'online', qps: 980, price: '¥0.002/1K', context: '32K' },
  { id: 'm3', name: 'Qwen-VL-Max', provider: '通义', providerColor: '#8B5CF6', type: 'vision', status: 'online', qps: 460, price: '¥0.003/1K', context: '32K' },
  { id: 'm4', name: '豆包 Lite', provider: '豆包', providerColor: '#F59E0B', type: 'chat', status: 'online', qps: 1820, price: '¥0.0008/1K', context: '16K' },
  { id: 'm5', name: 'Kimi K2.6', provider: '月之暗面', providerColor: '#22C55E', type: 'chat', status: 'alert', qps: 0, price: '¥0.0015/1K', context: '128K' },
  { id: 'm6', name: 'DeepSeek R1', provider: 'DeepSeek', providerColor: '#3B82F6', type: 'reasoning', status: 'online', qps: 320, price: '¥0.0027/1K', context: '64K' },
  { id: 'm7', name: 'GLM-4-Plus', provider: '智谱', providerColor: '#06B6D4', type: 'chat', status: 'offline', qps: 0, price: '¥0.0018/1K', context: '128K' },
  { id: 'm8', name: 'MiniMax-Text-01', provider: 'MiniMax', providerColor: '#EC4899', type: 'chat', status: 'online', qps: 720, price: '¥0.0012/1K', context: '256K' },
])

const types = ['all', 'chat', 'vision', 'reasoning']
const statuses = ['all', 'online', 'offline', 'alert']

const filtered = computed(() => {
  return rows.value.filter(r => {
    if (typeFilter.value !== 'all' && r.type !== typeFilter.value) return false
    if (statusFilter.value !== 'all' && r.status !== statusFilter.value) return false
    if (search.value && !r.name.toLowerCase().includes(search.value.toLowerCase())) return false
    return true
  })
})

const totalCount = computed(() => rows.value.length)
const onlineCount = computed(() => rows.value.filter(r => r.status === 'online').length)
const alertCount = computed(() => rows.value.filter(r => r.status === 'alert').length)

function toggleStatus(row: Row): void {
  row.status = row.status === 'online' ? 'offline' : 'online'
  ui.pushToast(`${row.name} 已${row.status === 'online' ? '启用' : '停用'}`, 'success')
}

function remove(row: Row): void {
  if (!confirm(`确定删除模型 ${row.name}？`)) return
  rows.value = rows.value.filter(r => r.id !== row.id)
  ui.pushToast('已删除', 'success')
}

function add(): void {
  router.push({ name: 'admin-models-add' })
}
</script>

<template>
  <div class="models">
    <header class="head">
      <div>
        <h1>AI 模型管理</h1>
        <p>配置和管理所有可用的 AI 模型</p>
      </div>
      <button class="btn-primary" @click="add">
        <UiIcon name="add" :size="16" />
        <span>添加模型</span>
      </button>
    </header>

    <div class="stats">
      <div class="stat-card">
        <div class="stat-icon" style="background: rgba(99, 102, 241, 0.1); color: #6366F1;">
          <UiIcon name="memory" :size="20" />
        </div>
        <div>
          <div class="stat-num">{{ totalCount }}</div>
          <div class="stat-label">总模型数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: rgba(34, 197, 94, 0.1); color: #22C55E;">
          <UiIcon name="cloud_done" :size="20" />
        </div>
        <div>
          <div class="stat-num">{{ onlineCount }}</div>
          <div class="stat-label">在线服务</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: rgba(245, 158, 11, 0.1); color: #F59E0B;">
          <UiIcon name="warning" :size="20" />
        </div>
        <div>
          <div class="stat-num">{{ alertCount }}</div>
          <div class="stat-label">告警</div>
        </div>
      </div>
    </div>

    <div class="filters">
      <div class="search-box">
        <UiIcon name="search" :size="16" className="search-icon" />
        <input v-model="search" type="text" placeholder="搜索模型..." />
      </div>
      <select v-model="typeFilter" class="select">
        <option v-for="t in types" :key="t" :value="t">{{ t === 'all' ? '所有类型' : t }}</option>
      </select>
      <select v-model="statusFilter" class="select">
        <option v-for="s in statuses" :key="s" :value="s">{{ s === 'all' ? '所有状态' : s === 'online' ? '在线' : s === 'offline' ? '离线' : '告警' }}</option>
      </select>
    </div>

    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>名称</th>
            <th>提供商</th>
            <th>类型</th>
            <th>状态</th>
            <th>QPS</th>
            <th>价格</th>
            <th>上下文</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in filtered" :key="r.id">
            <td>
              <div class="name-cell">
                <span class="dot" :style="{ background: r.providerColor }"></span>
                <strong>{{ r.name }}</strong>
              </div>
            </td>
            <td>{{ r.provider }}</td>
            <td>
              <span class="type-tag">{{ r.type }}</span>
            </td>
            <td>
              <span class="status" :class="`status-${r.status}`">
                <span class="dot" :class="`dot-${r.status}`"></span>
                {{ r.status === 'online' ? '在线' : r.status === 'offline' ? '离线' : '告警' }}
              </span>
            </td>
            <td class="num">{{ r.qps.toLocaleString() }}</td>
            <td class="num">{{ r.price }}</td>
            <td class="num">{{ r.context }}</td>
            <td>
              <div class="row-actions">
                <button class="row-btn" aria-label="编辑">
                  <UiIcon name="edit" :size="16" />
                </button>
                <button class="row-btn" :aria-label="r.status === 'online' ? '停用' : '启用'" @click="toggleStatus(r)">
                  <UiIcon :name="r.status === 'online' ? 'pause' : 'play_arrow'" :size="16" />
                </button>
                <button class="row-btn danger" aria-label="删除" @click="remove(r)">
                  <UiIcon name="delete" :size="16" />
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.models { display: flex; flex-direction: column; gap: 20px; }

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

.btn-primary {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 10px 18px;
  background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
  color: #FFFFFF;
  border-radius: var(--radius-lg);
  font-size: 14px;
  font-weight: 500;
  box-shadow: 0 2px 6px rgba(99, 102, 241, 0.25);
  transition: all 200ms;
}

.btn-primary:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.35);
}

.stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
}

.stat-icon {
  width: 44px;
  height: 44px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-md);
  flex: none;
}

.stat-num {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 12px;
  color: var(--text-secondary);
}

.filters {
  display: flex;
  gap: 8px;
  align-items: center;
}

.search-box {
  position: relative;
  width: 240px;
}

.search-box :deep(.search-icon) {
  position: absolute;
  left: 12px;
  top: 50%;
  transform: translateY(-50%);
  color: var(--text-disabled);
}

.search-box input {
  width: 100%;
  height: 36px;
  padding: 0 12px 0 36px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  font-size: 14px;
  color: var(--text-primary);
}

.search-box input:focus {
  outline: none;
  border-color: var(--brand-primary);
}

.select {
  height: 36px;
  padding: 0 12px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  color: var(--text-primary);
  font-size: 14px;
  cursor: pointer;
}

.table-wrap {
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th, td {
  text-align: left;
  padding: 12px 16px;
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

.name-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex: none;
}

.dot-online { background: #22C55E; box-shadow: 0 0 0 3px rgba(34, 197, 94, 0.2); }
.dot-offline { background: #9CA3AF; }
.dot-alert { background: #EF4444; box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.2); }

.type-tag {
  display: inline-block;
  padding: 2px 8px;
  background: var(--bg-hover);
  color: var(--text-secondary);
  border-radius: var(--radius-sm);
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.status {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  font-weight: 500;
}

.status-online { color: #22C55E; }
.status-offline { color: #9CA3AF; }
.status-alert { color: #EF4444; }

.num {
  font-variant-numeric: tabular-nums;
  color: var(--text-secondary);
}

.row-actions {
  display: flex;
  gap: 4px;
}

.row-btn {
  width: 28px;
  height: 28px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  transition: all 200ms;
}

.row-btn:hover {
  background: var(--bg-page);
  color: var(--text-primary);
}

.row-btn.danger:hover {
  background: rgba(239, 68, 68, 0.1);
  color: var(--text-error);
}
</style>
