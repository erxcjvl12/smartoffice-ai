<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useDocumentStore } from '../../stores/document'
import { useUiStore } from '../../stores/ui'
import FileIcon from '../../components/document/FileIcon.vue'
import UiIcon from '../../components/UiIcon.vue'
import EmptyState from '../../components/EmptyState.vue'

const router = useRouter()
const doc = useDocumentStore()
const ui = useUiStore()

const search = ref('')
const selectedFolder = ref<string>('all')
const selected = ref<Set<string>>(new Set())

const STATUS_META: Record<string, { label: string; color: string; bg: string }> = {
  parsed: { label: '已解析', color: '#22C55E', bg: 'rgba(34, 197, 94, 0.12)' },
  parsing: { label: '解析中', color: '#F59E0B', bg: 'rgba(245, 158, 11, 0.12)' },
  pending: { label: '等待中', color: '#6B6B80', bg: 'rgba(107, 107, 128, 0.12)' },
  failed: { label: '失败', color: '#EF4444', bg: 'rgba(239, 68, 68, 0.12)' },
}

const folders = computed(() => [
  { id: 'all', name: '全部文件', count: doc.files.length, icon: 'folder_open' },
  ...doc.folders.map(f => ({ id: f.id, name: f.name, count: f.fileCount, icon: 'folder' })),
  { id: 'starred', name: '收藏', count: 0, icon: 'star' },
  { id: 'recent', name: '最近', count: doc.recentFiles.length, icon: 'schedule' },
])

const filtered = computed(() => {
  let list = doc.files
  if (selectedFolder.value === 'recent') list = doc.recentFiles
  else if (selectedFolder.value !== 'all') {
    const folder = doc.folders.find(f => f.id === selectedFolder.value)
    if (folder) list = list.filter(f => f.folder === folder.id)
  }
  if (search.value) {
    const s = search.value.toLowerCase()
    list = list.filter(f => f.name.toLowerCase().includes(s))
  }
  return list
})

const allSelected = computed(() =>
  filtered.value.length > 0 && filtered.value.every(f => selected.value.has(f.id))
)

function toggleAll(): void {
  if (allSelected.value) selected.value.clear()
  else filtered.value.forEach(f => selected.value.add(f.id))
  selected.value = new Set(selected.value)
}

function toggleOne(id: string): void {
  if (selected.value.has(id)) selected.value.delete(id)
  else selected.value.add(id)
  selected.value = new Set(selected.value)
}

function openFile(id: string): void {
  doc.selectDoc(id)
  router.push({ name: 'document-detail', params: { id } })
}

function upload(): void {
  router.push({ name: 'document-upload' })
}

function batchDelete(): void {
  if (selected.value.size === 0) return
  if (!confirm(`确定删除选中的 ${selected.value.size} 个文件？`)) return
  selected.value.forEach(id => doc.deleteDoc(id))
  selected.value.clear()
  ui.pushToast('已删除', 'success')
}

function deleteOne(id: string, e: Event): void {
  e.stopPropagation()
  if (!confirm('确定删除此文件？')) return
  doc.deleteDoc(id)
  ui.pushToast('已删除', 'success')
}

function goQA(id: string, e: Event): void {
  e.stopPropagation()
  router.push({ name: 'document-qa', params: { id } })
}
</script>

<template>
  <div class="library">
    <aside class="side">
      <div class="side-head">
        <h2>文档库</h2>
      </div>
      <nav class="folders">
        <button
          v-for="f in folders"
          :key="f.id"
          class="folder"
          :class="{ active: selectedFolder === f.id }"
          @click="selectedFolder = f.id"
        >
          <UiIcon :name="f.icon" :size="18" />
          <span class="name">{{ f.name }}</span>
          <span class="count">{{ f.count }}</span>
        </button>
        <button class="folder new">
          <UiIcon name="add" :size="18" />
          <span class="name">新建文件夹</span>
        </button>
      </nav>
    </aside>

    <section class="main">
      <header class="top">
        <div class="search-box">
          <UiIcon name="search" :size="16" className="search-icon" />
          <input v-model="search" type="text" placeholder="搜索文档..." />
        </div>
        <div class="top-actions">
          <button v-if="selected.size > 0" class="btn-ghost" @click="batchDelete">
            <UiIcon name="delete" :size="16" /><span>删除 ({{ selected.size }})</span>
          </button>
          <button class="btn-primary" @click="upload">
            <UiIcon name="upload" :size="16" /><span>上传文档</span>
          </button>
        </div>
      </header>

      <div class="storage">
        <div class="storage-text">
          <span>存储空间</span>
          <strong>{{ doc.storageUsed.toFixed(1) }} / {{ doc.storageTotal }} GB</strong>
        </div>
        <div class="storage-bar">
          <div class="fill" :style="{ width: doc.storagePercent + '%' }"></div>
        </div>
        <span class="storage-pct">{{ doc.storagePercent }}%</span>
      </div>

      <div v-if="filtered.length === 0" class="empty-wrap">
        <EmptyState
          icon="folder_open"
          title="文件夹为空"
          description="上传你的第一份文档开始"
          action-label="上传文档"
          @action="upload"
        />
      </div>

      <div v-else class="table">
        <div class="thead">
          <div class="th col-check">
            <input
              type="checkbox"
              :checked="allSelected"
              @change="toggleAll"
              aria-label="全选"
            />
          </div>
          <div class="th col-name">名称</div>
          <div class="th col-size">大小</div>
          <div class="th col-pages">页数</div>
          <div class="th col-status">状态</div>
          <div class="th col-time">上传时间</div>
          <div class="th col-actions">操作</div>
        </div>
        <div
          v-for="file in filtered"
          :key="file.id"
          class="tr"
          :class="{ current: file.current }"
          @click="openFile(file.id)"
        >
          <div class="td col-check" @click.stop>
            <input
              type="checkbox"
              :checked="selected.has(file.id)"
              @change="toggleOne(file.id)"
              :aria-label="`选择 ${file.name}`"
            />
          </div>
          <div class="td col-name">
            <FileIcon :type="file.type" :size="24" />
            <div class="name-stack">
              <span class="filename">{{ file.name }}</span>
              <span v-if="file.current" class="current-tag">当前</span>
            </div>
          </div>
          <div class="td col-size">{{ file.size }}</div>
          <div class="td col-pages">{{ file.pages || '—' }}</div>
          <div class="td col-status">
            <span
              class="status"
              :style="{
                color: STATUS_META[file.status].color,
                background: STATUS_META[file.status].bg,
              }"
            >
              <span class="dot" :style="{ background: STATUS_META[file.status].color }"></span>
              {{ STATUS_META[file.status].label }}
              <span v-if="file.status === 'parsing'">{{ file.progress || 0 }}%</span>
            </span>
          </div>
          <div class="td col-time">{{ file.uploadedAt }}</div>
          <div class="td col-actions" @click.stop>
            <button class="row-action" :aria-label="`问答 ${file.name}`" @click="goQA(file.id, $event)">
              <UiIcon name="forum" :size="16" />
            </button>
            <button class="row-action" :aria-label="`下载 ${file.name}`">
              <UiIcon name="download" :size="16" />
            </button>
            <button class="row-action danger" :aria-label="`删除 ${file.name}`" @click="deleteOne(file.id, $event)">
              <UiIcon name="delete" :size="16" />
            </button>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.library {
  display: grid;
  grid-template-columns: 220px 1fr;
  height: 100%;
  background: var(--bg-page);
  overflow: hidden;
}

.side {
  border-right: 1px solid var(--border-base);
  background: var(--bg-card);
  overflow-y: auto;
  padding: 16px 12px;
}

.side-head h2 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 12px;
  padding: 0 8px;
}

.folders {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.folder {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  border-radius: var(--radius-md);
  font-size: 13px;
  color: var(--text-secondary);
  text-align: left;
  transition: all 200ms;
}

.folder:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.folder.active {
  background: var(--bg-brand-soft);
  color: var(--brand-primary);
}

.folder.new {
  color: var(--text-disabled);
  margin-top: 8px;
  border-top: 1px solid var(--border-base);
  padding-top: 12px;
  border-radius: 0;
}

.folder.new:hover {
  color: var(--brand-primary);
}

.folder .name { flex: 1; }
.folder .count {
  font-size: 11px;
  color: var(--text-disabled);
}

.main {
  display: flex;
  flex-direction: column;
  overflow: hidden;
  padding: 24px 32px;
}

.top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
  gap: 12px;
}

.search-box {
  position: relative;
  width: 320px;
  max-width: 100%;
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
  box-shadow: var(--shadow-focus);
}

.top-actions {
  display: flex;
  gap: 8px;
}

.btn-ghost,
.btn-primary {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  border-radius: var(--radius-lg);
  font-size: 13px;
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
  color: var(--text-error);
  border-color: var(--text-error);
}

.btn-primary {
  background: var(--brand-gradient);
  color: #FFFFFF;
  box-shadow: 0 2px 8px rgba(99, 102, 241, 0.3);
}

.btn-primary:hover {
  background: var(--brand-gradient-hover);
}

.storage {
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  margin-bottom: 16px;
}

.storage-text {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 13px;
}

.storage-text span { color: var(--text-secondary); }
.storage-text strong { color: var(--text-primary); }

.storage-bar {
  grid-column: 1 / 2;
  height: 6px;
  background: var(--bg-hover);
  border-radius: var(--radius-full);
  overflow: hidden;
}

.storage-bar .fill {
  height: 100%;
  background: var(--brand-gradient);
  transition: width 300ms;
}

.storage-pct {
  grid-column: 2 / 3;
  grid-row: 1 / 3;
  align-self: center;
  font-size: 13px;
  font-weight: 600;
  color: var(--brand-primary);
  font-variant-numeric: tabular-nums;
}

.table {
  flex: 1;
  overflow-y: auto;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
}

.thead,
.tr {
  display: grid;
  grid-template-columns: 40px minmax(200px, 1fr) 80px 70px 120px 130px 110px;
  align-items: center;
  padding: 0 16px;
}

.thead {
  position: sticky;
  top: 0;
  background: var(--bg-hover);
  border-bottom: 1px solid var(--border-base);
  height: 40px;
  font-size: 12px;
  font-weight: 500;
  color: var(--text-secondary);
  z-index: 1;
}

.tr {
  height: 56px;
  border-bottom: 1px solid var(--border-base);
  cursor: pointer;
  transition: background 200ms;
}

.tr:hover { background: var(--bg-hover); }
.tr.current { background: var(--bg-brand-soft); }
.tr:last-child { border-bottom: none; }

.td {
  font-size: 13px;
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.col-name { gap: 12px; }
.name-stack { display: flex; flex-direction: column; min-width: 0; }
.filename {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.current-tag {
  font-size: 10px;
  color: var(--brand-primary);
  font-weight: 500;
}

.status {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: var(--radius-full);
  font-size: 12px;
  font-weight: 500;
}

.status .dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

.col-time { color: var(--text-secondary); font-size: 12px; }

.col-actions {
  display: flex;
  gap: 4px;
  justify-content: flex-end;
}

.row-action {
  width: 28px;
  height: 28px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  transition: all 200ms;
}

.row-action:hover {
  background: var(--bg-card);
  color: var(--text-primary);
}

.row-action.danger:hover {
  background: rgba(239, 68, 68, 0.12);
  color: var(--text-error);
}

.empty-wrap {
  flex: 1;
  display: grid;
  place-items: center;
}

input[type='checkbox'] {
  width: 16px;
  height: 16px;
  accent-color: var(--brand-primary);
  cursor: pointer;
}

@media (max-width: 1024px) {
  .library { grid-template-columns: 1fr; }
  .side { display: none; }
  .thead, .tr {
    grid-template-columns: 40px 1fr 80px 100px 110px;
  }
  .col-pages, .col-actions { display: none; }
}
</style>
