import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export type Mode = 'quick' | 'deep'

export interface ModelOption {
  id: string
  name: string
  provider: string
  providerColor: string
  badge?: string
  group: 'recommended' | 'chat' | 'vision' | 'reasoning'
  description?: string
  contextWindow: number
}

export const useModelStore = defineStore('model', () => {
  const models = ref<ModelOption[]>([
    { id: 'deepseek-flash', name: 'DeepSeek Flash', provider: 'DeepSeek', providerColor: '#3B82F6', badge: '通用对话', group: 'recommended', contextWindow: 1000000 },
    { id: 'deepseek-v4-pro', name: 'DeepSeek V4 Pro', provider: 'DeepSeek', providerColor: '#3B82F6', badge: '深度推理', group: 'reasoning', contextWindow: 1000000 },
  ])

  const currentId = ref<string>('deepseek-flash')
  const searchOpen = ref<boolean>(false)
  const webSearch = ref<boolean>(false)

  const current = computed(() => models.value.find(m => m.id === currentId.value))

  const grouped = computed(() => {
    const result: Record<ModelOption['group'], ModelOption[]> = {
      recommended: [],
      chat: [],
      vision: [],
      reasoning: [],
    }
    models.value.forEach(m => result[m.group].push(m))
    return result
  })

  const GROUP_LABELS: Record<ModelOption['group'], string> = {
    recommended: '推荐',
    chat: '通用对话',
    vision: '多模态',
    reasoning: '深度推理',
  }

  function select(id: string): void {
    if (models.value.some(m => m.id === id)) {
      currentId.value = id
    }
  }

  function toggleSearch(): void {
    webSearch.value = !webSearch.value
  }

  function autoSelectForMode(mode: Mode): void {
    if (mode === 'quick') {
      const lite = models.value.find(m => m.id === 'deepseek-flash')
      if (lite) currentId.value = lite.id
    } else {
      const deep = models.value.find(m => m.id === 'deepseek-v4-pro')
      if (deep) currentId.value = deep.id
    }
  }

  return {
    models,
    currentId,
    current,
    searchOpen,
    webSearch,
    grouped,
    GROUP_LABELS,
    select,
    toggleSearch,
    autoSelectForMode,
  }
})
