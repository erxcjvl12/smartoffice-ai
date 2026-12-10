/**
 * useTypewriter — 打字机效果 composable
 *
 * 核心功能：
 *   - 接收一个会不断追加内容的 ref<string>（"源"）
 *   - 用 RAF 循环把"源"的字符以每帧 N 个的速率推送进"显示" ref
 *   - 输出完成后自动停止（不会继续消耗 CPU）
 *   - 源内容清空时显示内容同步重置（如重新生成）
 *   - 支持中英文混排：CJK 字符按 1 个计数，emoji 和代理对也按 1 个
 *
 * 用法：
 *   const full = computed(() => msg.content)
 *   const { displayed, isTyping, finish } = useTypewriter(full, { cps: 60 })
 *   // displayed 即为当前应该渲染到屏幕上的内容
 *   // isTyping 用来控制"闪烁光标"的显隐
 *   // finish() 可以立即把剩余字符全部展开（停止生成时调用）
 */
import { ref, watch, onBeforeUnmount, type Ref, type ComputedRef } from 'vue'

export interface TypewriterOptions {
  /** 每秒输出字符数（CPS），默认 80。中文体感 ~50，英文 ~120 */
  cps?: number
  /** 是否在源内容清空时重置显示内容，默认 true */
  resetOnEmpty?: boolean
}

export interface TypewriterReturn {
  /** 当前应当显示的字符串（已切片） */
  displayed: Ref<string>
  /** 是否正在打字（用于光标显隐） */
  isTyping: Ref<boolean>
  /** 立即展开全部剩余字符（停止生成时调用） */
  finish: () => void
  /** 当前已显示的字符数（调试用） */
  cursor: Ref<number>
}

/** 字符串 → 字符数组（正确处理代理对 / emoji / CJK） */
export function toChars(str: string): string[] {
  return Array.from(str)
}

export function useTypewriter(
  source: ComputedRef<string> | Ref<string>,
  options: TypewriterOptions = {}
): TypewriterReturn {
  const cps = Math.max(1, options.cps ?? 30)
  const resetOnEmpty = options.resetOnEmpty ?? true

  const displayed = ref<string>(source.value)
  const isTyping = ref<boolean>(false)
  const cursor = ref<number>(toChars(source.value).length)

  let rafId: number | null = null
  let lastTick = 0
  let perFrame = 0
  let pending = '' // 上次 tick 到现在的"已发生但未推送"的字符
  let stopped = false

  /** 推进一帧 */
  function tick(now: number): void {
    if (stopped) return
    if (!lastTick) lastTick = now
    const delta = now - lastTick
    lastTick = now

    // 把 elapsed 时间内应当推送的字符数加上（累积，跨帧不丢）
    perFrame += (cps * delta) / 1000
    let step = Math.floor(perFrame)
    perFrame -= step
    if (step <= 0) {
      rafId = requestAnimationFrame(tick)
      return
    }

    // 一次最多推 64 字符，避免长任务
    step = Math.min(step, 64)
    const target = toChars(pending || source.value).length
    const next = Math.min(target, cursor.value + step)
    if (next > cursor.value) {
      const all = toChars(pending || source.value)
      displayed.value = all.slice(0, next).join('')
      cursor.value = next
    }

    if (cursor.value >= target) {
      // 已追平源 → 停止 RAF，等下一次源变化再唤醒
      isTyping.value = false
      pending = ''
      perFrame = 0
      lastTick = 0
      rafId = null
      return
    }
    rafId = requestAnimationFrame(tick)
  }

  function wake(): void {
    if (stopped) return
    if (rafId !== null) return
    isTyping.value = true
    lastTick = 0
    rafId = requestAnimationFrame(tick)
  }

  // 监听源内容变化
  watch(
    () => source.value,
    (next, prev) => {
      if (next === prev) return
      // 源被清空 → 重置显示
      if (resetOnEmpty && next === '') {
        displayed.value = ''
        cursor.value = 0
        pending = ''
        isTyping.value = false
        if (rafId !== null) {
          cancelAnimationFrame(rafId)
          rafId = null
        }
        return
      }
      // 源被"截断"（重新生成）→ 同步重置
      if (toChars(next).length < cursor.value) {
        displayed.value = next
        cursor.value = toChars(next).length
        pending = ''
        isTyping.value = false
        if (rafId !== null) {
          cancelAnimationFrame(rafId)
          rafId = null
        }
        return
      }
      wake()
    }
  )

  function finish(): void {
    stopped = false // 允许再次唤醒
    displayed.value = source.value
    cursor.value = toChars(source.value).length
    pending = ''
    isTyping.value = false
    perFrame = 0
    lastTick = 0
    if (rafId !== null) {
      cancelAnimationFrame(rafId)
      rafId = null
    }
  }

  onBeforeUnmount(() => {
    stopped = true
    if (rafId !== null) cancelAnimationFrame(rafId)
  })

  return { displayed, isTyping, finish, cursor }
}
