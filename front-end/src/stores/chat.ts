import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useModelStore, type Mode } from './model'
import { streamChat } from '../api/chat'

export type MessageStatus = 'pending' | 'streaming' | 'done' | 'stopped' | 'error'

export interface SourceRef {
  index: number
  title: string
  source: string
  publishedAt: string
  summary: string
  url: string
}

export interface AttachmentRef {
  /** Kimi file_id */
  kimi_file_id: string
  /** 文件名（用于显示） */
  filename: string
  /** 文件大小（字节） */
  size: number
  /** 文档语义类型（pdf/doc/xls/...） */
  type?: string
  /** 状态 */
  status: 'ready' | 'processing' | 'failed' | string
  /** 扩展名 */
  ext?: string
}

export interface Message {
  id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  createdAt: string
  status: MessageStatus
  mode?: Mode
  modelId?: string
  thinking?: string
  sources?: SourceRef[]
  images?: string[]
  /** 该消息附带的文档（仅 user 消息） */
  attachments?: AttachmentRef[]
  file?: { name: string; size: string }
  voice?: { duration: number; src?: string }
  feedback?: 'up' | 'down' | null
}

export interface Session {
  id: string
  title: string
  createdAt: string
  updatedAt: string
  messages: Message[]
  mode: Mode
  pinned?: boolean
  group: 'today' | 'yesterday' | 'week' | 'earlier'
}

const MOCK_SESSIONS: Session[] = [
  {
    id: 's-001',
    title: '产品发布会周报起草',
    createdAt: new Date(Date.now() - 1000 * 60 * 30).toISOString(),
    updatedAt: new Date(Date.now() - 1000 * 60 * 30).toISOString(),
    mode: 'deep',
    group: 'today',
    messages: [
      {
        id: 'm-1',
        role: 'user',
        content: '帮我起草一份产品发布会的周报，包含筹备进度、风险与下周计划。',
        createdAt: new Date().toISOString(),
        status: 'done',
      },
    ],
  },
  {
    id: 's-002',
    title: 'Q2 财报关键指标分析',
    createdAt: new Date(Date.now() - 1000 * 60 * 90).toISOString(),
    updatedAt: new Date(Date.now() - 1000 * 60 * 90).toISOString(),
    mode: 'deep',
    group: 'today',
    messages: [],
  },
  {
    id: 's-003',
    title: '竞品功能对比',
    createdAt: new Date(Date.now() - 1000 * 60 * 60 * 12).toISOString(),
    updatedAt: new Date(Date.now() - 1000 * 60 * 60 * 12).toISOString(),
    mode: 'quick',
    group: 'today',
    messages: [],
  },
  {
    id: 's-004',
    title: '采购合同条款审查',
    createdAt: new Date(Date.now() - 1000 * 60 * 60 * 24).toISOString(),
    updatedAt: new Date(Date.now() - 1000 * 60 * 60 * 24).toISOString(),
    mode: 'deep',
    group: 'yesterday',
    messages: [],
  },
  {
    id: 's-005',
    title: '会议纪要整理',
    createdAt: new Date(Date.now() - 1000 * 60 * 60 * 36).toISOString(),
    updatedAt: new Date(Date.now() - 1000 * 60 * 60 * 36).toISOString(),
    mode: 'quick',
    group: 'yesterday',
    messages: [],
  },
  {
    id: 's-006',
    title: '用户访谈数据归纳',
    createdAt: new Date(Date.now() - 1000 * 60 * 60 * 24 * 3).toISOString(),
    updatedAt: new Date(Date.now() - 1000 * 60 * 60 * 24 * 3).toISOString(),
    mode: 'deep',
    group: 'week',
    messages: [],
  },
  {
    id: 's-007',
    title: 'API 文档草拟',
    createdAt: new Date(Date.now() - 1000 * 60 * 60 * 24 * 4).toISOString(),
    updatedAt: new Date(Date.now() - 1000 * 60 * 60 * 24 * 4).toISOString(),
    mode: 'deep',
    group: 'week',
    messages: [],
  },
  {
    id: 's-008',
    title: '招聘 JD 优化',
    createdAt: new Date(Date.now() - 1000 * 60 * 60 * 24 * 5).toISOString(),
    updatedAt: new Date(Date.now() - 1000 * 60 * 60 * 24 * 5).toISOString(),
    mode: 'quick',
    group: 'week',
    messages: [],
  },
  {
    id: 's-009',
    title: '市场调研报告整理',
    createdAt: new Date(Date.now() - 1000 * 60 * 60 * 24 * 14).toISOString(),
    updatedAt: new Date(Date.now() - 1000 * 60 * 60 * 24 * 14).toISOString(),
    mode: 'deep',
    group: 'earlier',
    messages: [],
  },
]

const SAMPLE_AI_REPLY = `## 产品发布会周报（草稿）

**周期**：2026-07-09 ~ 2026-07-15
**负责人**：林启明

### 一、本周进展
1. **场地确认**：已完成主舞台、灯光音响的二次勘验，签订了 50% 预付款合同。
2. **物料制作**：主视觉 KV 已交付 3 版，演讲背景视频完成初剪。
3. **媒体邀请**：累计触达 38 家媒体，已确认出席 22 家。

### 二、关键风险
- ⚠️ **嘉宾行程冲突**：3 位演讲嘉宾存在档期变更可能，需本周内完成最终确认。
- ⚠️ **直播平台压测**：上周测试出现 5s 卡顿，需协调 CDN 厂商提前扩容。

### 三、下周计划
| 日期 | 事项 | 负责人 |
|------|------|--------|
| 07-16 | 嘉宾档期最终确认 | 张老师 |
| 07-17 | KV 终稿定版 | 设计组 |
| 07-18 | 全流程彩排 | 导演组 |

> 建议：将彩排前移至 07-17 晚，以预留应急时间。

如需补充某个模块，可以告诉我。`

export const useChatStore = defineStore('chat', () => {
  const sessions = ref<Session[]>([...MOCK_SESSIONS])
  const currentSessionId = ref<string | null>(null)
  const mode = ref<Mode>('deep')
  const streaming = ref<boolean>(false)
  let activeController: AbortController | null = null

  const modelStore = useModelStore()
  modelStore.autoSelectForMode(mode.value)

  const currentSession = computed(() =>
    sessions.value.find(s => s.id === currentSessionId.value) || null
  )

  const groupedSessions = computed(() => {
    const result: Record<Session['group'], Session[]> = {
      today: [],
      yesterday: [],
      week: [],
      earlier: [],
    }
    sessions.value.forEach(s => result[s.group].push(s))
    return result
  })

  const GROUP_LABELS: Record<Session['group'], string> = {
    today: '今天',
    yesterday: '昨天',
    week: '7 天内',
    earlier: '更早',
  }

  function createSession(title = '新对话'): string {
    const id = 's-' + Date.now()
    const now = new Date().toISOString()
    const session: Session = {
      id,
      title,
      createdAt: now,
      updatedAt: now,
      mode: mode.value,
      group: 'today',
      messages: [],
    }
    sessions.value.unshift(session)
    currentSessionId.value = id
    return id
  }

  function selectSession(id: string): void {
    currentSessionId.value = id
    const s = sessions.value.find(s => s.id === id)
    if (s) mode.value = s.mode
  }

  function deleteSession(id: string): void {
    const idx = sessions.value.findIndex(s => s.id === id)
    if (idx >= 0) {
      sessions.value.splice(idx, 1)
      if (currentSessionId.value === id) currentSessionId.value = null
    }
  }

  function renameSession(id: string, title: string): void {
    const s = sessions.value.find(s => s.id === id)
    if (s) s.title = title
  }

  function togglePin(id: string): void {
    const s = sessions.value.find(s => s.id === id)
    if (s) s.pinned = !s.pinned
  }

  function setMode(next: Mode): void {
    mode.value = next
    if (currentSession.value) currentSession.value.mode = next
    modelStore.autoSelectForMode(next)
  }

  function appendMessage(message: Omit<Message, 'id' | 'createdAt' | 'status'> & Partial<Pick<Message, 'status'>>): string {
    if (!currentSession.value) createSession()
    const id = 'm-' + Date.now() + '-' + Math.random().toString(36).slice(2, 6)
    const msg: Message = {
      id,
      createdAt: new Date().toISOString(),
      status: 'done',
      ...message,
    } as Message
    currentSession.value!.messages.push(msg)
    currentSession.value!.updatedAt = msg.createdAt
    if (currentSession.value!.messages.length === 1 && message.role === 'user') {
      currentSession.value!.title = message.content.slice(0, 24)
    }
    return id
  }

  function updateMessage(id: string, patch: Partial<Message>): void {
    const msg = currentSession.value?.messages.find(m => m.id === id)
    if (msg) Object.assign(msg, patch)
  }

  async function streamReply(
    prompt: string,
    attachments?: AttachmentRef[],
  ): Promise<void> {
    if (activeController) return
    if (!currentSession.value) createSession()
    const session = currentSession.value!
    const selectedModel = modelStore.currentId
    const selectedMode = mode.value
    const controller = new AbortController()
    activeController = controller
    const userId = appendMessage({
      role: 'user',
      content: prompt,
      attachments: attachments && attachments.length ? attachments : undefined,
    })
    void userId
    const aiId = appendMessage({
      role: 'assistant',
      content: '',
      mode: selectedMode,
      modelId: selectedModel,
      status: 'streaming',
    })
    streaming.value = true

    try {
      const msgs = session.messages
        .filter(m => m.role !== 'system' && m.id !== aiId && m.status === 'done' && m.content.trim())
        .map(m => ({ role: m.role as 'user' | 'assistant', content: m.content }))
      const kimiIds = (attachments ?? [])
        .map(a => a.kimi_file_id)
        .filter(Boolean)
      for await (const chunk of streamChat(msgs, kimiIds, selectedModel, {
        mode: selectedMode,
        signal: controller.signal,
        onReasoning: (text) => {
          const msg = session.messages.find(m => m.id === aiId)
          if (msg) msg.thinking = (msg.thinking || '') + text
        },
      })) {
        const msg = session.messages.find(m => m.id === aiId)
        if (msg) msg.content += chunk
      }
      const msg = session.messages.find(m => m.id === aiId)
      if (msg) msg.status = controller.signal.aborted ? 'stopped' : 'done'
    } catch (error: unknown) {
      const msg = session.messages.find(m => m.id === aiId)
      if (msg) {
        msg.status = controller.signal.aborted ? 'stopped' : 'error'
        if (!controller.signal.aborted) {
          const message = error instanceof Error ? error.message : 'AI 请求失败，请重试。'
          msg.content += `${msg.content ? '\n\n' : ''}${message}`
        }
      }
    } finally {
      activeController = null
      streaming.value = false
    }
  }

  function stopStreaming(): void {
    activeController?.abort()
    streaming.value = false
    const msg = [...(currentSession.value?.messages ?? [])]
      .reverse()
      .find(m => m.role === 'assistant' && m.status === 'streaming')
    if (msg) msg.status = 'stopped'
  }

  function clearAll(): void {
    sessions.value = []
    currentSessionId.value = null
  }

  return {
    sessions,
    currentSessionId,
    currentSession,
    groupedSessions,
    mode,
    streaming,
    GROUP_LABELS,
    createSession,
    selectSession,
    deleteSession,
    renameSession,
    togglePin,
    setMode,
    appendMessage,
    updateMessage,
    streamReply,
    stopStreaming,
    clearAll,
  }
})
