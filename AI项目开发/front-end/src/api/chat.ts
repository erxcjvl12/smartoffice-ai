const BASE = import.meta.env.VITE_API_BASE_URL || ''
export interface ChatMessage { role: 'user' | 'assistant' | 'system'; content: string }

export async function* streamChat(messages: ChatMessage[], model?: string): AsyncGenerator<string> {
  const resp = await fetch(`${BASE}/api/v1/chat/completions`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ messages, model }),
  })
  if (!resp.ok) throw new Error(`Chat API error ${resp.status}`)
  const reader = resp.body?.getReader()
  if (!reader) throw new Error('No stream')
  const dec = new TextDecoder(); let buf = ''
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buf += dec.decode(value, { stream: true })
    const lines = buf.split('\n'); buf = lines.pop() || ''
    for (const line of lines) {
      if (!line.startsWith('data: ')) continue
      const d = line.slice(6).trim()
      if (d === '[DONE]') return
      try { const p = JSON.parse(d); if (p.c) yield p.c; if (p.e) throw new Error(p.e) } catch (e) { if (e instanceof Error && e.message !== '') throw e }
    }
  }
}
