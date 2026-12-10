import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi, type UserInfo } from '../api/auth'
import { bindTokenSource } from '../api/http'
import { bindChatTokenSource } from '../api/chat'
import { pickMotto } from '../utils/mottos'

/**
 * 前端 User 模型（与后端 UserInfo 对齐）
 * - 简化版：不再使用 email/phone 作为必填字段
 */
export interface User {
  id: string | number
  name: string
  username?: string
  email?: string | null
  avatar: string
  bio?: string
  /** MBTI 性格类型（16 种之一） */
  mbti?: string
  /** 公司 */
  company?: string
  /** 学校 */
  school?: string
  /** 座右铭 */
  motto?: string
  role: 'user' | 'admin' | 'vip' | string
  verified: boolean
  createdAt: string
}

/** 后端用户 → 前端 User 转换 */
function toFrontendUser(u: UserInfo): User {
  return {
    id: u.id,
    name: u.username,
    username: u.username,
    email: u.email ?? null,
    avatar:
      u.avatar ||
      `https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=professional%20portrait%20photo%20soft%20light%20dark%20background&image_size=square`,
    role: (u.role as User['role']) || 'user',
    verified: u.status === 1,
    createdAt: new Date().toISOString(),
  }
}

export const useUserStore = defineStore('user', () => {
  const current = ref<User | null>(null)
  const token = ref<string | null>(null)
  const refreshToken = ref<string | null>(null)
  const rememberMe = ref<boolean>(false)
  const loading = ref<boolean>(false)

  // 把 token getter 注入 http / chat 拦截器，解决未勾选"记住我"时 401 问题
  bindTokenSource(() => token.value)
  bindChatTokenSource(() => token.value)

  const isAuthenticated = computed(() => !!token.value && !!current.value)

  /**
   * 用户名登录
   * @param payload.username 后端使用 username 字段
   */
  async function login(payload: {
    username: string
    password: string
    remember?: boolean
  }): Promise<void> {
    loading.value = true
    try {
      const res = await authApi.login({
        username: payload.username,
        password: payload.password,
        remember_me: payload.remember ?? false,
      })
      token.value = res.access_token
      refreshToken.value = res.refresh_token
      current.value = toFrontendUser(res.user)
      rememberMe.value = !!payload.remember

      if (payload.remember) {
        // 记住我：同时写 localStorage，刷新后仍能恢复
        localStorage.setItem('soa-user', JSON.stringify(current.value))
        localStorage.setItem('soa-token', res.access_token)
        localStorage.setItem('soa-refresh', res.refresh_token)
      } else {
        // 不勾选"记住我"：token 只放 Pinia 内存，靠 http 拦截器从 store 拿
        // 但为了 http.ts 拦截器稳定读 localStorage（兜底），同步写一份 sessionStorage
        // sessionStorage 关闭标签页后自动清空，符合"不记住"语义
        try {
          sessionStorage.setItem('soa-token', res.access_token)
        } catch {
          /* 忽略 */
        }
      }
    } finally {
      loading.value = false
    }
  }

  /**
   * 用户注册（仅用户名+密码）
   * - 成功后自动登录（写入 token + current）
   * - 自动持久化到 localStorage（防止刷新页面丢失会话）
   */
  async function register(payload: {
    username: string
    password: string
  }): Promise<void> {
    loading.value = true
    try {
      const res = await authApi.register(payload)
      token.value = res.access_token
      refreshToken.value = res.refresh_token
      const newUser: User = {
        id: res.user_id,
        name: res.username,
        username: res.username,
        email: null,
        avatar: `https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=professional%20portrait%20photo%20soft%20light%20dark%20background&image_size=square`,
        motto: pickMotto(res.user_id),
        role: 'user',
        verified: true,
        createdAt: new Date().toISOString(),
      }
      current.value = newUser
      rememberMe.value = true // 注册后默认记住登录状态

      // 持久化会话（避免刷新页面丢失登录）
      persistSession(newUser, res.access_token, res.refresh_token)
    } finally {
      loading.value = false
    }
  }

  /**
   * 将会话信息持久化到 localStorage
   */
  function persistSession(user: User, accessToken: string, refresh: string | null): void {
    try {
      localStorage.setItem('soa-user', JSON.stringify(user))
      localStorage.setItem('soa-token', accessToken)
      if (refresh) {
        localStorage.setItem('soa-refresh', refresh)
      }
    } catch (err) {
      console.warn('[user store] localStorage 写入失败：', err)
    }
  }

  /**
   * 退出登录
   */
  function logout(): void {
    current.value = null
    token.value = null
    refreshToken.value = null
    localStorage.removeItem('soa-user')
    localStorage.removeItem('soa-token')
    localStorage.removeItem('soa-refresh')
    try {
      sessionStorage.removeItem('soa-token')
    } catch {
      /* 忽略 */
    }
  }

  /**
   * 恢复会话（页面刷新后）
   */
  function restoreSession(): void {
    const saved = localStorage.getItem('soa-user')
    const savedToken = localStorage.getItem('soa-token')
    const savedRefresh = localStorage.getItem('soa-refresh')
    if (saved && savedToken) {
      try {
        current.value = JSON.parse(saved)
        token.value = savedToken
        refreshToken.value = savedRefresh
      } catch {
        // 忽略损坏数据
      }
      return
    }
    // 兜底：从 sessionStorage 恢复（不勾选"记住我"时，刷新后还有效）
    try {
      const ssToken = sessionStorage.getItem('soa-token')
      if (ssToken) {
        token.value = ssToken
      }
    } catch {
      /* 忽略 */
    }
  }

  /**
   * 更新资料
   */
  function updateProfile(patch: Partial<User>): void {
    if (current.value) {
      current.value = { ...current.value, ...patch }
      localStorage.setItem('soa-user', JSON.stringify(current.value))
    }
  }

  return {
    current,
    token,
    refreshToken,
    rememberMe,
    loading,
    isAuthenticated,
    login,
    register,
    logout,
    restoreSession,
    updateProfile,
    persistSession,
  }
})
