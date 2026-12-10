import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export type AnimationMode = 'on' | 'off' | 'reduce'
export type CodeFont = 'JetBrains Mono' | 'Fira Code' | 'SF Mono'

export interface NotificationPrefs {
  pushEnabled: boolean
  emailEnabled: boolean
  desktopEnabled: boolean
  weeklyReport: boolean
  productUpdate: boolean
}

export const useSettingsStore = defineStore('settings', () => {
  const fontSize = ref<number>(14) // px
  const codeFont = ref<CodeFont>('JetBrains Mono')
  const animation = ref<AnimationMode>('on')
  const notifications = ref<NotificationPrefs>({
    pushEnabled: true,
    emailEnabled: true,
    desktopEnabled: false,
    weeklyReport: true,
    productUpdate: false,
  })

  const animationClass = computed(() => {
    if (animation.value === 'off') return 'no-anim'
    if (animation.value === 'reduce') return 'reduce-anim'
    return ''
  })

  function setFontSize(size: number): void {
    fontSize.value = size
    document.documentElement.style.setProperty('--fs-body', size + 'px')
  }

  function setCodeFont(font: CodeFont): void {
    codeFont.value = font
    document.documentElement.style.setProperty('--font-mono', `"${font}", "Fira Code", "SF Mono", Consolas, monospace`)
  }

  function setAnimation(mode: AnimationMode): void {
    animation.value = mode
    if (mode === 'off') {
      document.documentElement.classList.add('reduce-anim')
      document.documentElement.classList.add('no-anim')
    } else if (mode === 'reduce') {
      document.documentElement.classList.add('reduce-anim')
      document.documentElement.classList.remove('no-anim')
    } else {
      document.documentElement.classList.remove('reduce-anim', 'no-anim')
    }
  }

  function togglePref(key: keyof NotificationPrefs): void {
    notifications.value[key] = !notifications.value[key]
  }

  return {
    fontSize,
    codeFont,
    animation,
    notifications,
    animationClass,
    setFontSize,
    setCodeFont,
    setAnimation,
    togglePref,
  }
})
