import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export type DocStatus = 'parsed' | 'parsing' | 'pending' | 'failed'

export interface Folder {
  id: string
  name: string
  fileCount: number
  updatedAt: string
  icon: string
}

export interface DocumentItem {
  id: string
  name: string
  type: 'pdf' | 'doc' | 'xls' | 'ppt' | 'txt' | 'image'
  size: string
  pages?: number
  segments?: number
  status: DocStatus
  progress?: number
  uploadedAt: string
  folder?: string
  current?: boolean
}

const FOLDERS: Folder[] = [
  { id: 'f-1', name: '产品文档', fileCount: 12, updatedAt: '2 小时前', icon: 'folder' },
  { id: 'f-2', name: '财务报表', fileCount: 8, updatedAt: '昨天', icon: 'folder' },
  { id: 'f-3', name: '合同协议', fileCount: 5, updatedAt: '3 天前', icon: 'folder' },
]

const FILES: DocumentItem[] = [
  { id: 'd-001', name: '采购合同.pdf', type: 'pdf', size: '2.4 MB', pages: 15, segments: 45, status: 'parsed', uploadedAt: '2026-07-13 10:30', current: true },
  { id: 'd-002', name: 'Q2 财务报告.xlsx', type: 'xls', size: '1.2 MB', status: 'parsed', uploadedAt: '2026-07-12 14:22' },
  { id: 'd-003', name: '产品发布会方案.docx', type: 'doc', size: '890 KB', pages: 8, segments: 32, status: 'parsed', uploadedAt: '2026-07-11 09:15' },
  { id: 'd-004', name: '市场调研报告.pdf', type: 'pdf', size: '5.6 MB', pages: 42, status: 'parsing', progress: 65, uploadedAt: '2026-07-15 16:40' },
  { id: 'd-005', name: '团队建设方案.pptx', type: 'ppt', size: '3.2 MB', status: 'parsed', uploadedAt: '2026-07-10 11:00' },
  { id: 'd-006', name: '数据字典.txt', type: 'txt', size: '128 KB', status: 'pending', uploadedAt: '2026-07-15 17:20' },
  { id: 'd-007', name: '用户访谈纪要.pdf', type: 'pdf', size: '1.8 MB', pages: 12, segments: 28, status: 'parsed', uploadedAt: '2026-07-09 14:00' },
  { id: 'd-008', name: '产品架构图.png', type: 'image', size: '540 KB', status: 'parsed', uploadedAt: '2026-07-08 10:00' },
]

export const useDocumentStore = defineStore('document', () => {
  const folders = ref<Folder[]>([...FOLDERS])
  const files = ref<DocumentItem[]>([...FILES])
  const currentDocId = ref<string>('d-001')
  const storageUsed = ref<number>(2.4) // GB
  const storageTotal = ref<number>(5) // GB

  const currentDoc = computed(() => files.value.find(d => d.id === currentDocId.value))

  const storagePercent = computed(() =>
    Math.min(100, Math.round((storageUsed.value / storageTotal.value) * 100))
  )

  const recentFiles = computed(() =>
    [...files.value]
      .sort((a, b) => b.uploadedAt.localeCompare(a.uploadedAt))
      .slice(0, 12)
  )

  function selectDoc(id: string): void {
    currentDocId.value = id
    const doc = files.value.find(d => d.id === id)
    if (doc) doc.current = true
    files.value.forEach(d => {
      if (d.id !== id) d.current = false
    })
  }

  function deleteDoc(id: string): void {
    const idx = files.value.findIndex(d => d.id === id)
    if (idx >= 0) files.value.splice(idx, 1)
    if (currentDocId.value === id) currentDocId.value = files.value[0]?.id || ''
  }

  return {
    folders,
    files,
    currentDocId,
    currentDoc,
    storageUsed,
    storageTotal,
    storagePercent,
    recentFiles,
    selectDoc,
    deleteDoc,
  }
})
