<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useModelStore } from '../stores/model'
import { useUiStore } from '../stores/ui'
import UiIcon from './UiIcon.vue'

const model = useModelStore()
const ui = useUiStore()

const open = ref(false)
const query = ref('')
const root = ref<HTMLElement | null>(null)

const grouped = computed(() => {
  const q = query.value.trim().toLowerCase()
  if (!q) return model.grouped
  const filter = (arr: typeof model.models) =>
    arr.filter(m => m.name.toLowerCase().includes(q) || m.provider.toLowerCase().includes(q))
  return {
    recommended: filter(model.grouped.recommended),
    chat: filter(model.grouped.chat),
    vision: filter(model.grouped.vision),
    reasoning: filter(model.grouped.reasoning),
  }
})

const totalCount = computed(() =>
  Object.values(grouped.value).reduce((sum, arr) => sum + arr.length, 0)
)

function toggle(): void {
  open.value = !open.value
  if (open.value) query.value = ''
}

function select(id: string): void {
  model.select(id)
  open.value = false
  ui.pushToast(`已切换至 ${model.current?.name}`, 'success')
}

function onDocClick(e: MouseEvent): void {
  if (root.value && !root.value.contains(e.target as Node)) {
    open.value = false
  }
}

onMounted(() => document.addEventListener('click', onDocClick))
onUnmounted(() => document.removeEventListener('click', onDocClick))
</script>

<template>
  <div ref="root" class="model-selector">
    <button
      class="trigger"
      :class="{ open }"
      :aria-expanded="open"
      aria-haspopup="listbox"
      @click="toggle"
    >
      <span class="dot" :style="{ background: model.current?.providerColor }"></span>
      <span class="name">{{ model.current?.name ?? '选择模型' }}</span>
      <UiIcon :name="open ? 'expand_less' : 'expand_more'" :size="16" />
    </button>

    <transition name="dropdown">
      <div v-if="open" class="dropdown" role="listbox">
        <div class="search-bar">
          <UiIcon name="search" :size="16" className="search-icon" />
          <input
            v-model="query"
            type="text"
            placeholder="搜索模型..."
            aria-label="搜索模型"
          />
        </div>

        <div class="groups">
          <template v-for="(items, key) in grouped" :key="key">
            <div v-if="items.length" class="group">
              <div class="group-title">{{ model.GROUP_LABELS[key] }}</div>
              <button
                v-for="m in items"
                :key="m.id"
                class="item"
                :class="{ selected: m.id === model.currentId }"
                role="option"
                :aria-selected="m.id === model.currentId"
                @click="select(m.id)"
              >
                <span class="check">
                  <UiIcon v-if="m.id === model.currentId" name="check" :size="16" />
                </span>
                <span class="item-dot" :style="{ background: m.providerColor }"></span>
                <span class="item-name">{{ m.name }}</span>
                <span v-if="m.badge" class="item-badge">{{ m.badge }}</span>
              </button>
            </div>
          </template>

          <div v-if="totalCount === 0" class="empty">
            <UiIcon name="search_off" :size="20" />
            <span>未找到匹配的模型</span>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<style scoped>
.model-selector {
  position: relative;
}

.trigger {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  height: 36px;
  padding: 0 var(--space-3);
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  color: var(--text-primary);
  font-size: var(--fs-body);
  transition: background var(--dur-fast), border-color var(--dur-fast);
}

.trigger:hover {
  background: var(--bg-hover);
  border-color: var(--bg-selected);
}

.trigger.open {
  border-color: var(--brand-primary);
  box-shadow: var(--shadow-focus);
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: var(--radius-full);
  flex: none;
}

.name {
  max-width: 160px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.dropdown {
  position: absolute;
  top: calc(100% + 6px);
  left: 0;
  width: 280px;
  max-height: 400px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-dropdown);
  z-index: var(--z-model-dropdown);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.search-bar {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-3) var(--space-4);
  border-bottom: 1px solid var(--border-base);
}

.search-bar :deep(.search-icon) {
  color: var(--text-disabled);
}

.search-bar input {
  flex: 1;
  font-size: var(--fs-body-sm);
  color: var(--text-primary);
  background: transparent;
}

.search-bar input::placeholder {
  color: var(--text-disabled);
}

.groups {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-1) 0;
}

.group + .group {
  margin-top: var(--space-3);
}

.group-title {
  font-size: var(--fs-body-sm);
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  padding: var(--space-2) var(--space-4);
}

.item {
  display: flex;
  align-items: center;
  width: 100%;
  gap: var(--space-2);
  padding: 10px var(--space-4);
  font-size: var(--fs-body);
  color: var(--text-primary);
  text-align: left;
  transition: background var(--dur-fast), padding var(--dur-fast);
}

.item:hover {
  background: var(--bg-hover);
}

.item.selected {
  background: var(--bg-brand-soft);
  border-left: 3px solid var(--brand-primary);
  padding-left: calc(var(--space-4) - 3px);
}

.check {
  width: 16px;
  height: 16px;
  flex: none;
  color: var(--brand-primary);
  display: grid;
  place-items: center;
}

.item-dot {
  width: 10px;
  height: 10px;
  border-radius: var(--radius-full);
  flex: none;
}

.item-name {
  flex: 1;
  min-width: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.item-badge {
  font-size: var(--fs-body-sm);
  color: var(--text-secondary);
  background: var(--bg-hover);
  padding: 2px 6px;
  border-radius: var(--radius-sm);
  flex: none;
}

.empty {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  padding: var(--space-6);
  color: var(--text-disabled);
  font-size: var(--fs-body-sm);
}

.dropdown-enter-active,
.dropdown-leave-active {
  transition: opacity var(--dur-base) var(--ease-out),
    transform var(--dur-base) var(--ease-out);
  transform-origin: top center;
}
.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: scaleY(0.95) translateY(-4px);
}
</style>
