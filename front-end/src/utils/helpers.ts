/**
 * 通用工具函数
 */
import { ref, onBeforeUnmount } from 'vue'

/**
 * 防抖：在停止触发 wait ms 后才执行
 * - 立即返回包装函数
 * - 支持取消
 */
export function debounce<T extends (...args: any[]) => any>(
  fn: T,
  wait: number,
): T & { cancel: () => void; flush: () => void } {
  let timer: ReturnType<typeof setTimeout> | null = null
  let lastArgs: Parameters<T> | null = null

  const wrapped = ((...args: Parameters<T>) => {
    lastArgs = args
    if (timer) clearTimeout(timer)
    timer = setTimeout(() => {
      timer = null
      fn(...args)
    }, wait)
  }) as T & { cancel: () => void; flush: () => void }

  wrapped.cancel = () => {
    if (timer) clearTimeout(timer)
    timer = null
    lastArgs = null
  }

  wrapped.flush = () => {
    if (timer) clearTimeout(timer)
    timer = null
    if (lastArgs) {
      fn(...lastArgs)
      lastArgs = null
    }
  }

  return wrapped
}

/**
 * 重试：失败后自动重试指定次数（指数退避）
 */
export async function withRetry<T>(
  fn: () => Promise<T>,
  options: {
    retries?: number
    delay?: number
    backoff?: number
    shouldRetry?: (err: unknown) => boolean
  } = {},
): Promise<T> {
  const { retries = 1, delay = 800, backoff = 2, shouldRetry } = options
  let attempt = 0
  let lastErr: unknown
  while (attempt <= retries) {
    try {
      return await fn()
    } catch (err) {
      lastErr = err
      if (attempt === retries) break
      if (shouldRetry && !shouldRetry(err)) break
      const wait = delay * Math.pow(backoff, attempt)
      await new Promise((r) => setTimeout(r, wait))
      attempt++
    }
  }
  throw lastErr
}

/**
 * 邮箱格式校验（基础）
 */
export function isEmail(v: string): boolean {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)
}

/**
 * 用户名格式校验（字母/数字/下划线，3-50 字符）
 */
export function isUsername(v: string): boolean {
  return /^[A-Za-z0-9_]{3,50}$/.test(v)
}

/**
 * 中国大陆手机号校验
 */
export function isPhoneCN(v: string): boolean {
  return /^1[3-9]\d{9}$/.test(v)
}

/**
 * 密码强度评分（0-4）
 *  - 0: 空
 *  - 1: 弱
 *  - 2: 中
 *  - 3: 强
 *  - 4: 极强
 */
export function passwordStrength(p: string): number {
  if (!p) return 0
  let s = 0
  if (p.length >= 8) s++
  if (/[A-Z]/.test(p)) s++
  if (/[0-9]/.test(p)) s++
  if (/[^A-Za-z0-9]/.test(p)) s++
  return Math.min(4, s)
}

/**
 * 生成用户名替代建议（当原名被占用时使用）
 * - 输入：原始用户名
 * - 输出：3 个候选名（加后缀数字 / 加 _xx / 加年份）
 * - 不保证可用，仍需前端再次校验
 */
export function suggestUsernames(base: string, count = 3): string[] {
  if (!base || base.length < 3) return []
  const clean = base.replace(/[^A-Za-z0-9_]/g, '').slice(0, 40) || 'user'
  const out: string[] = []
  const seen = new Set<string>()

  // 候选池
  const candidates = [
    `${clean}_${Math.floor(10 + Math.random() * 90)}`, // _12
    `${clean}${new Date().getFullYear()}`, // 2026
    `${clean}_${Math.floor(100 + Math.random() * 900)}`, // _123
    `${clean}.x`, // _x
    `the_${clean}`, // the_
    `${clean}01`, // 01
  ]
  for (const c of candidates) {
    if (out.length >= count) break
    if (c.length > 50) continue
    if (seen.has(c)) continue
    seen.add(c)
    out.push(c)
  }
  return out
}

/**
 * 60s 倒计时辅助（用于"发送验证码"按钮）
 * - 返回可响应式绑定的 remaining 秒数
 * - 在 onUnmounted 中自动清理
 */
export function useCountdown(seconds: number) {
  const remaining = ref(0)
  let timer: ReturnType<typeof setInterval> | null = null

  function start(s = seconds) {
    stop()
    remaining.value = s
    timer = setInterval(() => {
      if (remaining.value > 0) {
        remaining.value--
      } else {
        stop()
      }
    }, 1000)
  }

  function stop() {
    if (timer) {
      clearInterval(timer)
      timer = null
    }
  }

  onBeforeUnmount(stop)

  return { remaining, start, stop }
}
