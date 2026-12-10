<script setup lang="ts">
import UiIcon from './UiIcon.vue'

withDefaults(defineProps<{
  icon?: string
  title?: string
  description?: string
}>(), {
  icon: 'inbox',
})
</script>

<template>
  <div class="empty-state">
    <div class="icon-wrap">
      <UiIcon :name="icon" :size="40" />
    </div>
    <h3 v-if="title">{{ title }}</h3>
    <p v-if="description">{{ description }}</p>
    <div v-if="$slots.default" class="actions">
      <slot />
    </div>
  </div>
</template>

<style scoped>
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: var(--space-12) var(--space-4);
  color: var(--text-secondary);
}

.icon-wrap {
  width: 80px;
  height: 80px;
  display: grid;
  place-items: center;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-full);
  color: var(--text-disabled);
  margin-bottom: var(--space-4);
}

h3 {
  font-size: var(--fs-module-title);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-2);
}

p {
  font-size: var(--fs-body-sm);
  color: var(--text-secondary);
  max-width: 320px;
  margin: 0;
}

.actions {
  margin-top: var(--space-4);
}
</style>
