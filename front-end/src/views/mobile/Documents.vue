<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useDocumentStore } from '../../stores/document'
import { useUiStore } from '../../stores/ui'
import FileIcon from '../../components/document/FileIcon.vue'
import ActionSheet from '../../components/ActionSheet.vue'

const router = useRouter()
const doc = useDocumentStore()
const ui = useUiStore()

const showUpload = ref(false)

const STATUS_META: Record<string, { label: string; color: string; bg: string }> = {
  parsed: { label: '已就绪', color: '#22C55E', bg: 'rgba(34, 197, 94, 0.1)' },
  parsing: { label: '解析中', color: '#F59E0B', bg: 'rgba(245, 158, 11, 0.1)' },
  pending: { label: '等待中', color: '#6B6B80', bg: 'rgba(107, 107, 128, 0.1)' },
  failed: { label: '失败', color: '#EF4444', bg: 'rgba(239, 68, 68, 0.1)' },
}

const uploadOptions = computed(() => [
  { label: '拍照', icon: 'photo_camera', onClick: () => ui.pushToast('打开相机（占位）', 'info') },
  { label: '从相册选择', icon: 'photo_library', onClick: () => ui.pushToast('打开相册（占位）', 'info') },
  { label: '从文件选择', icon: 'description', onClick: () => router.push({ name: 'document-upload' }) },
])

const recent = computed(() => doc.recentFiles)

function openFile(id: string): void {
  doc.selectDoc(id)
  void router.push({ name: 'document-detail', params: { id } })
}

function askAI(id: string): void {
  void router.push({ name: 'document-qa', params: { id } })
}

function getMeta(status: keyof typeof STATUS_META): { label: string; color: string; bg: string } {
  return STATUS_META[status] || STATUS_META.parsed
}
</script>

<template>
  <div class="docs">
    <header class="head">
      <h1>文档库</h1>
      <span class="storage">已用 {{ doc.storageUsed.toFixed(1) }} / {{ doc.storageTotal }} GB</span>
    </header>

    <div v-if="recent.length === 0" class="empty">
      <UiIcon name="folder_open" :size="48" />
      <h3>暂无文档</h3>
      <p>点击右下角按钮上传第一份文档</p>
    </div>

    <div v-else class="list">
      <article
        v-for="f in recent"
        :key="f.id"
        class="item"
        :class="{ current: f.current }"
        @click="openFile(f.id)"
      >
        <FileIcon :type="f.type" :size="32" />
        <div class="info">
          <span class="name">{{ f.name }}</span>
          <div class="meta">
            <span>{{ f.size }}</span>
            <span v-if="f.pages">· {{ f.pages }} 页</span>
            <span>· {{ f.uploadedAt }}</span>
          </div>
          <span
            class="status"
            :style="{ color: getMeta(f.status).color, background: getMeta(f.status).bg }"
          >
            <span class="dot" :style="{ background: getMeta(f.status).color }"></span>
            {{ getMeta(f.status).label }}
            <span v-if="f.status === 'parsing'">{{ f.progress || 0 }}%</span>
          </span>
        </div>
        <button class="ask" aria-label="问答" @click.stop="askAI(f.id)">
          <UiIcon name="forum" :size="18" />
        </button>
      </article>
    </div>

    <button class="fab" aria-label="上传文档" @click="showUpload = true">
      <UiIcon name="add" :size="24" />
    </button>

    <ActionSheet
      :open="showUpload"
      title="选择上传方式"
      :options="uploadOptions"
      @close="showUpload = false"
    />
  </div>
</template>

<style scoped>
.docs {
  padding: var(--space-4) 16px 100px;
}

.head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: var(--space-4);
}

.head h1 {
  font-size: 22px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.storage {
  font-size: 12px;
  color: var(--text-secondary);
}

.empty {
  text-align: center;
  padding: 80px 20px;
  color: var(--text-secondary);
}

.empty :deep(.material-symbols-outlined) {
  color: var(--text-disabled);
  margin-bottom: var(--space-2);
}

.empty h3 {
  font-size: 16px;
  color: var(--text-primary);
  margin: 0 0 4px;
}

.empty p {
  font-size: 13px;
  margin: 0;
}

.list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  cursor: pointer;
  transition: background 200ms, border-color 200ms, transform 150ms;
}

.item:active {
  transform: scale(0.98);
}

.item.current {
  border-color: var(--brand-primary);
  background: var(--bg-brand-soft);
}

.info {
  flex: 1;
  min-width: 0;
}

.name {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.meta {
  display: flex;
  gap: 4px;
  font-size: 12px;
  color: var(--text-secondary);
  margin: 4px 0 6px;
}

.status {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 2px 8px;
  font-size: 11px;
  font-weight: 500;
  border-radius: var(--radius-sm);
}

.status .dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: currentColor;
}

.ask {
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  color: var(--text-secondary);
  background: var(--bg-hover);
  flex: none;
  transition: background 150ms, color 150ms;
}

.ask:hover {
  background: var(--bg-brand-soft);
  color: var(--brand-primary);
}

.fab {
  position: fixed;
  right: 24px;
  bottom: 88px;
  left: auto;
  width: 56px;
  height: 56px;
  display: grid;
  place-items: center;
  background: var(--brand-gradient);
  color: #fff;
  border-radius: 50%;
  box-shadow: var(--shadow-brand-soft);
  z-index: var(--z-sticky);
  transition: transform 150ms, box-shadow 200ms;
}

.fab:active {
  transform: scale(0.95);
  box-shadow: var(--shadow-brand-strong);
}
</style>
