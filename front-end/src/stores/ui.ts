import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export type Theme = 'dark' | 'light'
export type ToastKind = 'info' | 'success' | 'warning' | 'error'
export interface Toast {
  id: number
  kind: ToastKind
  message: string
  duration: number
}

export const useUiStore = defineStore('ui', () => {
  // 主题
  const theme = ref<Theme>('dark')
  const accentColor = ref<string>('#6366F1')

  // 侧边栏
  const sidebarOpen = ref<boolean>(true)
  const sidebarCollapsed = ref<boolean>(false)

  // 右侧面板
  const rightPanelOpen = ref<boolean>(true)

  // 移动端
  const isMobile = ref<boolean>(false)

  // 模态
  const activeModal = ref<string | null>(null)
  const modalProps = ref<Record<string, unknown>>({})

  // Toast
  const toasts = ref<Toast[]>([])
  let toastSeq = 0

  // 强调色选项（规范 11.2）
  const accentColors = ['#6366F1', '#3B82F6', '#8B5CF6', '#22C55E', '#F59E0B']

  const isDark = computed(() => theme.value === 'dark')

  function initTheme(): void {
    const saved = localStorage.getItem('soa-theme') as Theme | null
    if (saved === 'light' || saved === 'dark') {
      theme.value = saved
    }
    const savedAccent = localStorage.getItem('soa-accent')
    if (savedAccent) accentColor.value = savedAccent
    applyTheme()
    applyAccent()
    detectMobile()
    window.addEventListener('resize', detectMobile)
  }

  function applyTheme(): void {
    const root = document.documentElement
    if (theme.value === 'light') {
      root.classList.add('theme-light')
    } else {
      root.classList.remove('theme-light')
    }
  }

  function applyAccent(): void {
    document.documentElement.style.setProperty('--brand-primary', accentColor.value)
  }

  function setTheme(next: Theme): void {
    theme.value = next
    localStorage.setItem('soa-theme', next)
    applyTheme()
  }

  function setAccent(color: string): void {
    accentColor.value = color
    localStorage.setItem('soa-accent', color)
    applyAccent()
  }

  function detectMobile(): void {
    isMobile.value = window.innerWidth < 768
    if (isMobile.value) {
      sidebarOpen.value = false
      rightPanelOpen.value = false
    }
  }

  function toggleSidebar(): void {
    sidebarOpen.value = !sidebarOpen.value
  }

  function setRightPanel(open: boolean): void {
    rightPanelOpen.value = open
  }

  function openModal(name: string, props: Record<string, unknown> = {}): void {
    activeModal.value = name
    modalProps.value = props
  }

  function closeAllModals(): void {
    activeModal.value = null
    modalProps.value = {}
  }

  function pushToast(message: string, kind: ToastKind = 'info', duration = 3000): void {
    const id = ++toastSeq
    toasts.value.push({ id, message, kind, duration })
    if (duration > 0) {
      setTimeout(() => removeToast(id), duration)
    }
  }

  function removeToast(id: number): void {
    const idx = toasts.value.findIndex(t => t.id === id)
    if (idx >= 0) toasts.value.splice(idx, 1)
  }

  return {
    theme,
    accentColor,
    accentColors,
    sidebarOpen,
    sidebarCollapsed,
    rightPanelOpen,
    isMobile,
    activeModal,
    modalProps,
    toasts,
    isDark,
    initTheme,
    setTheme,
    setAccent,
    toggleSidebar,
    setRightPanel,
    openModal,
    closeAllModals,
    pushToast,
    removeToast,
  }
})
