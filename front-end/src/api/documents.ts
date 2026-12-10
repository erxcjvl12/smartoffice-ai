/**
 * 文档相关 API
 * - uploadDocument: 上传文件到 Kimi 解析
 * - listDocuments:  当前用户的文档列表
 * - deleteDocument: 删除文档
 * - retryDocument:  重试拉取 Kimi 解析
 */
import { http } from './http'

export interface DocumentInfo {
  id: number
  kimi_file_id: string
  filename: string
  file_ext: string
  file_type: string
  file_size: number
  status: 'processing' | 'ready' | 'failed' | string
  error_message: string | null
  extracted_chars: number
  created_at: string
  updated_at: string
}

export interface DocumentListResp {
  items: DocumentInfo[]
  total: number
}

/**
 * 上传文件到后端 → 转发 Kimi 解析
 * 走 multipart/form-data，axios 会自动处理
 */
export async function uploadDocument(file: File): Promise<DocumentInfo> {
  const fd = new FormData()
  fd.append('file', file, file.name)
  const data = await http.post<DocumentInfo>('/api/v1/documents/upload', fd, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 90_000, // 大文件可能耗时
  })
  return data as DocumentInfo
}

export async function listDocuments(): Promise<DocumentListResp> {
  const data = await http.get<DocumentListResp>('/api/v1/documents', {
    params: { limit: 200 },
  })
  return (data as DocumentListResp) ?? { items: [], total: 0 }
}

export async function deleteDocument(docId: number): Promise<void> {
  await http.delete(`/api/v1/documents/${docId}`)
}

export async function retryDocument(docId: number): Promise<DocumentInfo> {
  const data = await http.post<DocumentInfo>(
    `/api/v1/documents/${docId}/retry`,
    {},
  )
  return data as DocumentInfo
}

/** 字节数 → 人类可读 */
export function formatBytes(b: number): string {
  if (!b && b !== 0) return '—'
  const units = ['B', 'KB', 'MB', 'GB']
  let i = 0
  let n = b
  while (n >= 1024 && i < units.length - 1) {
    n /= 1024
    i++
  }
  return `${n.toFixed(n < 10 && i > 0 ? 1 : 0)} ${units[i]}`
}
