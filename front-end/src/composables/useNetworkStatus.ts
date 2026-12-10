/**
 * 网络状态检测 Composable
 * - 监听浏览器 online/offline 事件
 * - 定期 ping 后端 health 接口
 * - 暴露响应式状态供 UI 展示
 */
import { ref, onMounted, onBeforeUnmount, readonly } from 'vue'
import http from '../api/http'

export type NetworkStatus = 'online' | 'offline' | 'checking'

export function useNetworkStatus() {
  const status = ref<NetworkStatus>('checking')
  const lastCheckAt = ref<number>(0)
  const latencyMs = ref<number>(-1)
  const errorMessage = ref<string>('')

  let pollTimer: ReturnType<typeof setInterval> | null = null

  async function check(manual = false): Promise<boolean> {
    // 浏览器层面已离线，无需再 ping
    if (!navigator.onLine) {
      status.value = 'offline'
      errorMessage.value = '浏览器已离线，请检查网络'
      return false
    }

    if (!manual) status.value = 'checking'
    const start = performance.now()
    try {
      // 用 3 秒超时（独立于全局 15s），避免健康检查阻塞太久
      // /health 路径在 vite.config.ts 已配置代理到后端
      await http.get('/health', { timeout: 3000 })
      latencyMs.value = Math.round(performance.now() - start)
      status.value = 'online'
      errorMessage.value = ''
      lastCheckAt.value = Date.now()
      return true
    } catch (err) {
      status.value = 'offline'
      latencyMs.value = -1
      const msg = err instanceof Error ? err.message : '未知错误'
      errorMessage.value = msg || '后端服务不可达'
      lastCheckAt.value = Date.now()
      return false
    }
  }

  function startPolling(intervalMs = 30_000) {
    stopPolling()
    pollTimer = setInterval(() => check(false), intervalMs)
  }

  function stopPolling() {
    if (pollTimer) {
      clearInterval(pollTimer)
      pollTimer = null
    }
  }

  function onOnline() {
    check(false)
  }
  function onOffline() {
    status.value = 'offline'
    errorMessage.value = '浏览器已离线'
  }

  onMounted(() => {
    window.addEventListener('online', onOnline)
    window.addEventListener('offline', onOffline)
    check(false)
    startPolling()
  })

  onBeforeUnmount(() => {
    window.removeEventListener('online', onOnline)
    window.removeEventListener('offline', onOffline)
    stopPolling()
  })

  return {
    status: readonly(status),
    lastCheckAt: readonly(lastCheckAt),
    latencyMs: readonly(latencyMs),
    errorMessage: readonly(errorMessage),
    check,
  }
}
