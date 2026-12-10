const BASE = import.meta.env.VITE_API_BASE_URL || ''

export interface ChatMessage { role: 'user' | 'assistant' | 'system'; content: string }
export interface ChatStreamOptions {
  mode?: 'quick' | 'deep'
  signal?: AbortSignal
  onReasoning?: (text: string) => void
}

let getTokenFromStore: (() => string | null) | null = null

export function bindChatTokenSource(fn: () => string | null): void {
  getTokenFromStore = fn
}

function resolveToken(): string | null {
  for (const storage of [localStorage, sessionStorage]) {
    try {
      const token = storage.getItem('soa-token')
      if (token && token !== 'undefined') return token
    } catch { /* 浏览器可能禁用存储，继续尝试 store。 */ }
  }
  return getTokenFromStore?.() ?? null
}

/** 消费后端 SSE；供应商故障明确报错，防止模拟回复掩盖接入问题。 */
export async function* streamChat(
  messages: ChatMessage[],
  attachments?: string[],
  model?: string,
  options: ChatStreamOptions = {},
): AsyncGenerator<string> {
  const token = resolveToken()
  const headers: Record<string, string> = { 'Content-Type': 'application/json' }
  if (token) headers.Authorization = `Bearer ${token}`
  const response = await fetch(`${BASE}/api/v1/chat/completions`, {
    method: 'POST', headers, signal: options.signal,
    body: JSON.stringify({ messages, attachments, model, mode: options.mode }),
  })
  if (!response.ok) {
    const error = await response.json().catch(() => null)
    throw new Error(error?.message || `对话请求失败（${response.status}）`)
  }
  if (!response.headers.get('content-type')?.includes('text/event-stream')) {
    throw new Error('对话接口未返回流式响应，请检查后端地址。')
  }
  const reader = response.body?.getReader()
  if (!reader) throw new Error('未收到 AI 响应流。')
  const decoder = new TextDecoder()
  let buffer = ''
  try {
    while (true) {
      const { done, value } = await reader.read()
      buffer += done ? decoder.decode() : decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''
      for (const line of lines) {
        if (!line.startsWith('data:')) continue
        const data = line.slice(5).trim()
        if (!data) continue
        if (data === '[DONE]') return
        const event = JSON.parse(data) as { c?: string; r?: string; e?: string }
        if (event.e) throw new Error(event.e)
        if (event.r) options.onReasoning?.(event.r)
        if (event.c) yield event.c
      }
      // 只有显式的 [DONE] 才表示成功；连接中断不能作为完整答案。
      if (done) throw new Error('AI 响应连接提前中断，请重试。')
    }
  } finally {
    await reader.cancel().catch(() => undefined)
    reader.releaseLock()
  }
}
