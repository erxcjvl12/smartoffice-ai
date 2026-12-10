/**
 * Axios HTTP 客户端
 * - 开发环境：通过 Vite 代理转发到后端（避免 CORS 预检失败）
 * - 生产环境：直接调用 VITE_API_BASE_URL
 * - 自动注入 Authorization 头
 * - 统一响应格式：{ code, message, data, timestamp } → 自动解包为 data
 * - 统一错误处理（token 过期自动登出 + 友好错误消息）
 */
import axios, { type AxiosError, type InternalAxiosRequestConfig } from 'axios'

// ===================== 基础配置 =====================
// 开发环境使用空字符串（相对路径，走 Vite 代理）
// 生产环境从环境变量读取完整后端地址
const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL as string) ?? ''

export const http = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// 调试模式：开发环境输出请求日志
const DEBUG = import.meta.env.DEV

// ===================== Token 解析（兼容 localStorage + Pinia store） =====================
/**
 * 解决：未勾选"记住我"时 token 只在 Pinia store 里，localStorage 拿不到 → 401 → 跳登录
 * - 由 user store 在初始化时把 useUserStore 注入到 getTokenFromStore
 * - 这里优先读 localStorage，读不到就回退到 store
 */
let getTokenFromStore: (() => string | null) | null = null

/**
 * 由 stores/user.ts 在初始化时调用，把自己注入进来
 */
export function bindTokenSource(fn: () => string | null): void {
  getTokenFromStore = fn
}

function resolveToken(): string | null {
  // 1) 优先 localStorage（remember me 时写入）
  const ls = localStorage.getItem('soa-token')
  if (ls && ls !== 'undefined') return ls
  // 2) sessionStorage（不勾选"记住我"时写入，关闭标签页后清空）
  try {
    const ss = sessionStorage.getItem('soa-token')
    if (ss && ss !== 'undefined') return ss
  } catch {
    /* 忽略 */
  }
  // 3) Pinia store 兜底
  if (getTokenFromStore) {
    try {
      const t = getTokenFromStore()
      if (t && t !== 'undefined') return t
    } catch {
      /* 忽略 */
    }
  }
  return null
}

// ===================== 请求拦截器 =====================
http.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = resolveToken()
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`
  }
  if (DEBUG) {
    const fullUrl = `${config.baseURL ?? ''}${config.url ?? ''}`
    console.log(`[HTTP] ${config.method?.toUpperCase()} ${fullUrl}`)
  }
  return config
})

// ===================== 类型：后端统一响应 =====================
interface ApiEnvelope<T = unknown> {
  code: number
  message: string
  data: T | null
  timestamp?: number
  errors?: Array<{ field: string; reason: string }>
}

// ===================== 响应拦截器 =====================
http.interceptors.response.use(
  // 成功响应：自动解包 data
  (response) => {
    const body = response.data as ApiEnvelope | undefined

    if (body && typeof body === 'object' && 'code' in body) {
      // 业务成功（2xx）
      if (body.code >= 200 && body.code < 300) {
        // 将解包后的 data 返回给调用方
        return body.data as unknown
      }

      // 业务失败（4xx/5xx 但 HTTP 200）
      if (body.code === 401) {
        // token 过期
        localStorage.removeItem('soa-token')
        localStorage.removeItem('soa-user')
        if (window.location.pathname !== '/login') {
          window.location.href = '/login'
        }
      }

      // 业务异常，构造错误对象
      const err = new Error(body.message || '请求失败') as Error & {
        code?: number
        body?: ApiEnvelope
      }
      err.code = body.code
      err.body = body
      return Promise.reject(err)
    }

    // 非标准响应（健康检查等）
    return response.data
  },

  // HTTP 错误（4xx/5xx/网络错误）
  (error: AxiosError<ApiEnvelope>) => {
    const status = error.response?.status
    const body = error.response?.data
    const fullUrl = `${error.config?.baseURL ?? ''}${error.config?.url ?? ''}`

    if (DEBUG) {
      console.error(`[HTTP ERROR] ${error.config?.method?.toUpperCase()} ${fullUrl}`, {
        status,
        code: error.code,
        message: error.message,
        body,
      })
    }

    if (status === 401) {
      localStorage.removeItem('soa-token')
      localStorage.removeItem('soa-user')
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }

    // 友好错误消息
    let message = ''
    if (body?.message) {
      message = body.message
    } else if (error.code === 'ERR_NETWORK') {
      // 区分两种情况：
      // 1. 直接连后端（baseURL 含 8000）→ 后端未启动
      // 2. 走 Vite 代理（baseURL 为空）→ Vite 转发失败（多因后端未启动或 CORS）
      message = API_BASE_URL
        ? `网络连接失败，请检查后端服务是否启动（${API_BASE_URL}）`
        : `网络连接失败，请检查：(1) 后端服务是否在 http://127.0.0.1:8000 运行；(2) Vite 代理是否生效；(3) 浏览器请使用 http://localhost:5173 或 http://127.0.0.1:5173 访问（不要用 file://）`
    } else if (error.code === 'ECONNABORTED') {
      message = '请求超时，请稍后重试'
    } else if (status && status >= 500) {
      message = '服务器内部错误，请稍后重试'
    } else if (status && status >= 400) {
      message = `请求错误 (${status})`
    } else {
      message = error.message || '请求失败'
    }

    // 验证错误时附加字段信息
    const err = new Error(message) as Error & {
      status?: number
      code?: number
      fieldErrors?: Array<{ field: string; reason: string }>
      originalError?: AxiosError
    }
    err.status = status
    err.code = body?.code
    err.fieldErrors = body?.errors
    err.originalError = error
    return Promise.reject(err)
  },
)

// ===================== 工具：检查是否后端在线 =====================
export async function checkBackendHealth(): Promise<boolean> {
  try {
    await http.get('/health', { timeout: 3000 })
    return true
  } catch {
    return false
  }
}

export default http
