/**
 * useAutoScroll — 智能滚动 composable（增强版）
 *
 * 规则：
 *   1. 仅在 AI 流式输出时（isStreaming=true）才会自动滚动到底部
 *   2. 用户主动向上滚动 → 暂停自动滚动（pinned 状态）
 *   3. 用户重新滚回到底部 → 自动恢复滚动
 *   4. AI 开始流式回复时，如用户仍在底部附近则跟随到底部
 *   5. RAF + 80ms 节流 + ResizeObserver 监控高度变化（更可靠）
 *
 * 用法：
 *   const messagesEl = ref<HTMLDivElement | null>(null)        // 滚动容器
 *   const contentEl = ref<HTMLDivElement | null>(null)         // 内容容器（messages-inner）
 *   const scroll = useAutoScroll(messagesEl, contentEl, () => chat.streaming)
 *
 *   // AI 流式回复开始
 *   watch(() => messages.value.length, () => scroll.onAiStreamStart())
 *
 *   // 用户主动滚轮：直接绑 @scroll
 *   @scroll="scroll.onScroll"
 */
import { ref, onBeforeUnmount, watch, type Ref, type ComputedRef } from 'vue'

/** 距底部 ≤ 此值视为"在底部"（用于 pinned 判定） */
const AT_BOTTOM_THRESHOLD = 120 // px
/** 距底部 ≤ 此值视为"在底部附近"（用于流式初始化的宽口径判定） */
const NEAR_BOTTOM_THRESHOLD = 300 // px

export interface UseAutoScrollReturn {
  /** 用户是否已离开底部（true 时暂停自动滚动） */
  pinned: Ref<boolean>
  /** 当前是否处于自动滚动中（仅当 streaming 且未 pinned） */
  isAutoScrolling: Ref<boolean>
  /** 滚到底部（smooth） */
  scrollToBottom: (smooth?: boolean) => void
  /** 强制滚到底部并取消 pinned（用户点击"回到最新" / 初始加载） */
  forceScrollToBottom: () => void
  /** AI 流式回复开始时调用，不会打断用户查看历史 */
  onAiStreamStart: () => void
  /** 流式输出字符时调用（内部已节流） */
  onStreamChunk: () => void
  /** 绑定到容器的 @scroll 回调 */
  onScroll: () => void
}

export function useAutoScroll(
  el: Ref<HTMLElement | null>,
  contentEl: Ref<HTMLElement | null> | null,
  isStreaming: ComputedRef<boolean> | Ref<boolean>
): UseAutoScrollReturn {
  const pinned = ref(false)
  const isAutoScrolling = ref(false)
  let rafScheduled = false
  let lastScrollAt = 0
  let lastHeight = 0
  const minInterval = 80 // ms 两次滚动最小间隔，避免逐字滚动造成卡顿
  let resizeObserver: ResizeObserver | null = null
  let scrollEndTimer: number | null = null
  let pendingScrollTimer: number | null = null
  let programmaticScrollTimer: number | null = null
  /** 标记是否刚被代码滚动（避免被识别为"用户主动滚动"） */
  let suppressNextScrollEvent = false

  /** 容器是否在底部 */
  function isAtBottom(): boolean {
    const node = el.value
    if (!node) return true
    return node.scrollHeight - node.scrollTop - node.clientHeight <= AT_BOTTOM_THRESHOLD
  }

  /** 容器是否接近底部 */
  function isNearBottom(): boolean {
    const node = el.value
    if (!node) return true
    return node.scrollHeight - node.scrollTop - node.clientHeight <= NEAR_BOTTOM_THRESHOLD
  }

  function beginProgrammaticScroll(duration = 260): void {
    suppressNextScrollEvent = true
    isAutoScrolling.value = true
    if (programmaticScrollTimer !== null) window.clearTimeout(programmaticScrollTimer)
    programmaticScrollTimer = window.setTimeout(() => {
      suppressNextScrollEvent = false
      isAutoScrolling.value = false
      programmaticScrollTimer = null
      pinned.value = !isAtBottom()
    }, duration)
  }

  function scrollToBottom(smooth = true): void {
    const node = el.value
    if (!node) return
    beginProgrammaticScroll(smooth ? 320 : 120)
    if (smooth) {
      node.scrollTo({ top: node.scrollHeight, behavior: 'smooth' })
    } else {
      node.scrollTop = node.scrollHeight
    }
  }

  function forceScrollToBottom(): void {
    pinned.value = false
    scrollToBottom(true)
  }

  /**
   * 内部：智能滚动（仅当未 pinned 且 流式时）
   * 由 ResizeObserver / 流式 watcher 触发
   */
  function tryAutoScroll(allowAfterNetworkDone = false): void {
    if (!isStreaming.value && !allowAfterNetworkDone) return
    if (pinned.value) return
    if (rafScheduled) return
    const now = performance.now()
    if (now - lastScrollAt < minInterval) {
      if (pendingScrollTimer !== null) return
      pendingScrollTimer = window.setTimeout(() => {
        pendingScrollTimer = null
        tryAutoScroll(allowAfterNetworkDone)
      }, minInterval - (now - lastScrollAt))
      return
    }
    lastScrollAt = now
    rafScheduled = true
    requestAnimationFrame(() => {
      rafScheduled = false
      if ((!isStreaming.value && !allowAfterNetworkDone) || pinned.value) return
      scrollToBottom(true)
    })
  }

  function onAiStreamStart(): void {
    if (pinned.value) return
    if (!isNearBottom()) return
    scrollToBottom(true)
  }

  /** 保留作为兜底（外部 watch 可调用） */
  function onStreamChunk(): void {
    tryAutoScroll(true)
  }

  function onScroll(): void {
    if (isAutoScrolling.value) return
    if (suppressNextScrollEvent) return
    // 用 scrollend 思路：等滚动停下来再判断（避免边滚边判定抖动）
    if (scrollEndTimer !== null) window.clearTimeout(scrollEndTimer)
    scrollEndTimer = window.setTimeout(() => {
      scrollEndTimer = null
      pinned.value = !isAtBottom()
    }, 120)
  }

  // ===== ResizeObserver：内容高度变化时触发自动滚动 =====
  function setupResizeObserver(): void {
    if (typeof ResizeObserver === 'undefined') return
    if (resizeObserver) resizeObserver.disconnect()
    const target = contentEl?.value ?? el.value
    if (!target) return
    lastHeight = target.scrollHeight
    resizeObserver = new ResizeObserver((entries) => {
      for (const entry of entries) {
        const h = entry.contentRect.height
        // 高度增长 → 触发自动滚动
        if (h > lastHeight) {
          tryAutoScroll()
        }
        lastHeight = h
      }
    })
    resizeObserver.observe(target)
  }

  // 监听元素挂载：el 一变就建立 observer
  watch(
    [el, contentEl],
    () => {
      // 等下一帧确保 DOM 渲染
      requestAnimationFrame(() => setupResizeObserver())
    },
    { immediate: true, flush: 'post' }
  )

  onBeforeUnmount(() => {
    if (resizeObserver) {
      resizeObserver.disconnect()
      resizeObserver = null
    }
    if (scrollEndTimer !== null) {
      window.clearTimeout(scrollEndTimer)
      scrollEndTimer = null
    }
    if (pendingScrollTimer !== null) {
      window.clearTimeout(pendingScrollTimer)
      pendingScrollTimer = null
    }
    if (programmaticScrollTimer !== null) {
      window.clearTimeout(programmaticScrollTimer)
      programmaticScrollTimer = null
    }
    pinned.value = false
    isAutoScrolling.value = false
  })

  return {
    pinned,
    isAutoScrolling,
    scrollToBottom,
    forceScrollToBottom,
    onAiStreamStart,
    onStreamChunk,
    onScroll,
  }
}
