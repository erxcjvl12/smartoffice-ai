<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUiStore } from '../../stores/ui'
import FileIcon from '../../components/document/FileIcon.vue'
import UiIcon from '../../components/UiIcon.vue'

const router = useRouter()
const ui = useUiStore()

const dragOver = ref(false)
const fileInput = ref<HTMLInputElement | null>(null)
const items = ref<Array<{
  id: string
  name: string
  size: number
  type: 'pdf' | 'doc' | 'xls' | 'ppt' | 'txt' | 'image'
  status: 'pending' | 'uploading' | 'done' | 'failed'
  progress: number
  paused: boolean
}>>([])

const SIZE_UNITS = ['B', 'KB', 'MB', 'GB']
function formatSize(b: number): string {
  let i = 0
  let n = b
  while (n >= 1024 && i < SIZE_UNITS.length - 1) { n /= 1024; i++ }
  return `${n.toFixed(n < 10 ? 1 : 0)} ${SIZE_UNITS[i]}`
}

function inferType(name: string): 'pdf' | 'doc' | 'xls' | 'ppt' | 'txt' | 'image' {
  const ext = name.split('.').pop()?.toLowerCase() || ''
  if (ext === 'pdf') return 'pdf'
  if (['doc', 'docx'].includes(ext)) return 'doc'
  if (['xls', 'xlsx', 'csv'].includes(ext)) return 'xls'
  if (['ppt', 'pptx'].includes(ext)) return 'ppt'
  if (['png', 'jpg', 'jpeg', 'gif', 'webp', 'svg'].includes(ext)) return 'image'
  return 'txt'
}

function onDragOver(e: DragEvent): void {
  e.preventDefault()
  dragOver.value = true
}

function onDragLeave(): void {
  dragOver.value = false
}

function onDrop(e: DragEvent): void {
  e.preventDefault()
  dragOver.value = false
  const files = e.dataTransfer?.files
  if (files) addFiles(files)
}

function onFileInput(e: Event): void {
  const files = (e.target as HTMLInputElement).files
  if (files) addFiles(files)
  if (fileInput.value) fileInput.value.value = ''
}

function addFiles(files: FileList): void {
  for (let i = 0; i < files.length; i++) {
    const f = files[i]
    items.value.push({
      id: 'f-' + Date.now() + '-' + i,
      name: f.name,
      size: f.size,
      type: inferType(f.name),
      status: 'pending',
      progress: 0,
      paused: false,
    })
  }
}

function removeItem(id: string): void {
  items.value = items.value.filter(i => i.id !== id)
}

function togglePause(id: string): void {
  const it = items.value.find(i => i.id === id)
  if (it) it.paused = !it.paused
}

function startUpload(): void {
  if (items.value.length === 0) return
  items.value.forEach(item => {
    if (item.status === 'pending' || item.status === 'failed') {
      item.status = 'uploading'
      item.progress = 0
      const interval = setInterval(() => {
        if (item.paused) return
        item.progress = Math.min(100, item.progress + Math.random() * 8 + 2)
        if (item.progress >= 100) {
          item.status = 'done'
          clearInterval(interval)
        }
      }, 200)
    }
  })
  ui.pushToast(`已上传 ${items.value.filter(i => i.status === 'done').length} 个文件`, 'success')
}
function close(): void {
  router.back()
}

function clickInput(): void {
  fileInput.value?.click()
}
</script>

<template>
  <div class="upload-overlay" @click.self="close">
    <div class="upload-card" role="dialog" aria-labelledby="upload-title">
      <header class="card-head">
        <h2 id="upload-title">涓婁紶鏂囨。</h2>
        <button class="close" aria-label="鍏抽棴" @click="close">
          <UiIcon name="close" :size="20" />
        </button>
      </header>

      <div
        class="dropzone"
        :class="{ active: dragOver }"
        @dragover="onDragOver"
        @dragleave="onDragLeave"
        @drop="onDrop"
        @click="clickInput"
        role="button"
        tabindex="0"
      >
        <UiIcon name="cloud_upload" :size="64" className="drop-icon" />
        <p class="drop-title">鎷栨嫿鏂囦欢鍒版澶勬垨<em>鐐瑰嚮閫夋嫨</em></p>
        <p class="drop-hint">鏀寔 PDF / Word / Excel / PPT / TXT / 鍥剧墖锛屽崟涓枃浠?鈮?50MB</p>
        <input
          ref="fileInput"
          type="file"
          multiple
          hidden
          @change="onFileInput"
        />
      </div>

      <div v-if="items.length" class="file-list">
        <div v-for="item in items" :key="item.id" class="file-item">
          <FileIcon :type="item.type" :size="32" />
          <div class="info">
            <div class="file-head">
              <span class="name">{{ item.name }}</span>
              <span class="size">{{ formatSize(item.size) }}</span>
            </div>
            <div class="progress-row">
              <div class="progress">
                <div class="fill" :style="{ width: item.progress + '%' }"></div>
              </div>
              <span class="status">
                <template v-if="item.status === 'pending'">等待中</template>
                <template v-else-if="item.status === 'uploading'">{{ Math.floor(item.progress) }}%</template>
                <template v-else-if="item.status === 'done'">鉁?瀹屾垚</template>
                <template v-else>澶辫触</template>
              </span>
            </div>
          </div>
          <div class="row-actions">
            <button v-if="item.status === 'uploading'" class="row-btn" :aria-label="item.paused ? '缁х画' : '鏆傚仠'" @click="togglePause(item.id)">
              <UiIcon :name="item.paused ? 'play_arrow' : 'pause'" :size="16" />
            </button>
            <button class="row-btn danger" aria-label="鍒犻櫎" @click="removeItem(item.id)">
              <UiIcon name="close" :size="16" />
            </button>
          </div>
        </div>
      </div>

      <footer class="card-foot">
        <button class="btn-ghost" @click="close">鍙栨秷</button>
        <button
          class="btn-primary"
          :disabled="items.length === 0"
          @click="startUpload"
        >
          <UiIcon name="upload" :size="16" />
          <span>开始上传</span>
        </button>
      </footer>
    </div>
  </div>
</template>

<style scoped>
.upload-overlay {
  position: fixed;
  inset: 0;
  z-index: 2000;
  background: rgba(0, 0, 0, 0.7);
  display: grid;
  place-items: center;
  padding: 24px;
  backdrop-filter: blur(8px);
  animation: fadeIn 200ms ease-out;
}

.upload-card {
  width: 100%;
  max-width: 640px;
  max-height: 90vh;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-2xl);
  box-shadow: 0 24px 64px rgba(0, 0, 0, 0.5);
  display: flex;
  flex-direction: column;
  animation: scaleIn 300ms cubic-bezier(0.4, 0, 0.2, 1);
}

.card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24px 32px 16px;
  border-bottom: 1px solid var(--border-base);
}

.card-head h2 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.close {
  width: 32px;
  height: 32px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  transition: all 200ms;
}

.close:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.dropzone {
  margin: 24px 32px 0;
  padding: 48px 24px;
  border: 2px dashed var(--border-base);
  border-radius: var(--radius-xl);
  text-align: center;
  cursor: pointer;
  transition: all 200ms;
  background: var(--bg-page);
}

.dropzone:hover,
.dropzone.active {
  border-color: var(--brand-primary);
  background: var(--bg-brand-soft);
}

.dropzone :deep(.drop-icon) {
  color: var(--text-disabled);
  margin-bottom: 12px;
  transition: color 200ms;
}

.dropzone:hover :deep(.drop-icon) { color: var(--brand-primary); }

.drop-title {
  font-size: 16px;
  color: var(--text-primary);
  margin: 0 0 8px;
}

.drop-title em {
  color: var(--brand-primary);
  font-style: normal;
  font-weight: 500;
}

.drop-hint {
  font-size: 12px;
  color: var(--text-secondary);
  margin: 0;
}

.file-list {
  flex: 1;
  overflow-y: auto;
  padding: 16px 32px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.file-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: var(--bg-page);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
}

.info {
  flex: 1;
  min-width: 0;
}

.file-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 6px;
}

.name {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  flex: 1;
  min-width: 0;
}

.size {
  font-size: 12px;
  color: var(--text-disabled);
  flex: none;
}

.progress-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.progress {
  flex: 1;
  height: 4px;
  background: var(--bg-hover);
  border-radius: var(--radius-full);
  overflow: hidden;
}

.progress .fill {
  height: 100%;
  background: var(--brand-gradient);
  transition: width 200ms;
}

.status {
  font-size: 12px;
  color: var(--text-secondary);
  font-variant-numeric: tabular-nums;
  min-width: 56px;
  text-align: right;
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
  background: var(--bg-hover);
  color: var(--text-primary);
}

.row-btn.danger:hover {
  background: rgba(239, 68, 68, 0.12);
  color: var(--text-error);
}

.card-foot {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 16px 32px 24px;
  border-top: 1px solid var(--border-base);
}

.btn-ghost,
.btn-primary {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 10px 20px;
  border-radius: var(--radius-lg);
  font-size: 14px;
  font-weight: 500;
  transition: all 200ms;
}

.btn-ghost {
  background: var(--bg-hover);
  color: var(--text-primary);
  border: 1px solid var(--border-base);
}

.btn-ghost:hover { background: var(--bg-selected); }

.btn-primary {
  background: var(--brand-gradient);
  color: #FFFFFF;
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.35);
}

.btn-primary:hover:not(:disabled) {
  background: var(--brand-gradient-hover);
}

.btn-primary:disabled {
  background: var(--bg-hover);
  color: var(--text-disabled);
  cursor: not-allowed;
  box-shadow: none;
}

@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
@keyframes scaleIn { from { opacity: 0; transform: scale(0.95); } to { opacity: 1; transform: scale(1); } }
</style>

