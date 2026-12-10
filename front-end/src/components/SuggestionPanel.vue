<script setup lang="ts">
import UiIcon from './UiIcon.vue'

const emit = defineEmits<{ select: [value: string] }>()

const suggestions = [
  { icon: 'edit_document', text: '帮我起草一份产品发布会的周报' },
  { icon: 'analytics', text: '分析下这篇技术文档的核心要点' },
  { icon: 'code', text: '用 Python 写一个简单的数据清洗脚本' },
  { icon: 'translate', text: '把这段英文合同翻译成中文' },
  { icon: 'fact_check', text: '帮我核对这个报告里的关键数据' },
  { icon: 'lightbulb', text: '为新项目起 5 个有创意的产品名称' },
]
</script>

<template>
  <section class="suggestions">
    <div class="divider"></div>
    <h2>
      <UiIcon name="emoji_objects" :size="20" />
      <span>你可以这样问我：</span>
    </h2>
    <div class="list">
      <button
        v-for="s in suggestions"
        :key="s.text"
        class="suggestion-item"
        @click="emit('select', s.text)"
      >
        <UiIcon :name="s.icon" :size="18" className="item-icon" />
        <span>{{ s.text }}</span>
      </button>
    </div>
  </section>
</template>

<style scoped>
.suggestions {
  width: 100%;
  max-width: 600px;
  margin: 0 auto;
}

.divider {
  width: 60%;
  height: 1px;
  background: var(--border-base);
  margin: 0 auto var(--space-6);
}

h2 {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  justify-content: center;
  font-size: var(--fs-body);
  color: var(--text-secondary);
  margin-bottom: var(--space-4);
}

.list {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.suggestion-item {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  width: 100%;
  padding: 14px var(--space-5);
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  text-align: left;
  color: var(--text-primary);
  font-size: var(--fs-body);
  transition: background var(--dur-fast), border-color var(--dur-fast), padding var(--dur-fast);
}

.suggestion-item :deep(.item-icon) {
  color: var(--brand-primary);
  flex: none;
}

.suggestion-item:hover {
  background: var(--bg-hover);
  border-color: var(--brand-primary);
  border-left: 3px solid var(--brand-primary);
  padding-left: calc(var(--space-5) - 3px);
}

.suggestion-item:active {
  transform: scale(0.99);
}
</style>
