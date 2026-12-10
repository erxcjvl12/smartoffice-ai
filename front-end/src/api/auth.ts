/**
 * 认证 API（简化版：基于用户名+密码）
 * - 与后端 /api/v1/auth/* 对接
 */
import http from './http'

// ===================== 类型定义 =====================
export interface RegisterPayload {
  username: string
  password: string
}

export interface LoginPayload {
  username: string
  password: string
  remember_me?: boolean
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
  expires_in: number
}

export interface RegisterResponse extends TokenResponse {
  user_id: number
  username: string
}

export interface UserInfo {
  id: number
  username: string
  email: string | null
  avatar: string | null
  phone: string | null
  role: string
  status: number
}

export interface LoginResponse extends TokenResponse {
  user: UserInfo
}

export interface AvailabilityResponse {
  field: 'username'
  value: string
  available: boolean
}

// ===================== 接口 =====================
export const authApi = {
  /** 注册（仅用户名+密码） */
  register(payload: RegisterPayload): Promise<RegisterResponse> {
    return http.post('/api/v1/auth/register', payload) as unknown as Promise<RegisterResponse>
  },

  /** 登录（基于用户名） */
  login(payload: LoginPayload): Promise<LoginResponse> {
    return http.post('/api/v1/auth/login', payload) as unknown as Promise<LoginResponse>
  },

  /** 刷新 token */
  refresh(refresh_token: string): Promise<TokenResponse> {
    return http.post('/api/v1/auth/refresh', { refresh_token }) as unknown as Promise<TokenResponse>
  },

  /** 获取当前用户 */
  me(): Promise<UserInfo> {
    return http.get('/api/v1/users/me') as unknown as Promise<UserInfo>
  },

  /**
   * 检查用户名是否已被注册
   * - 防抖由调用方控制（建议 500ms）
   * - 失败时返回 null，由调用方决定降级策略
   */
  async checkAvailability(value: string): Promise<AvailabilityResponse | null> {
    if (!value || value.length < 3) return null
    try {
      const res = (await http.get('/api/v1/auth/check-availability', {
        params: { field: 'username', value },
      })) as AvailabilityResponse
      return res
    } catch {
      return null
    }
  },
}

export default authApi
