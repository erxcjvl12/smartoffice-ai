<script setup lang="ts">
import UiIcon from './UiIcon.vue'
import type { SourceRef } from '../stores/chat'

defineProps<{ source: SourceRef; highlighted?: boolean }>()
</script>

<template>
  <article class="source-card" :class="{ highlighted }">
    <div class="index">📰 来源 {{ source.index }}</div>
    <a class="title" :href="source.url" target="_blank" rel="noopener">{{ source.title }}</a>
    <div class="meta">{{ source.source }} · {{ source.publishedAt }}</div>
    <p class="summary">{{ source.summary }}</p>
    <a class="read-more" :href="source.url" target="_blank" rel="noopener">
      阅读原文 <UiIcon name="arrow_forward" :size="12" />
    </a>
  </article>
</template>

<style scoped>
.source-card {
  padding: var(--space-4);
  background: var(--bg-hover);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  margin-bottom: var(--space-2);
  transition: background var(--dur-fast), border-color var(--dur-fast);
}

.source-card.highlighted {
  background: var(--bg-brand-soft);
  border-color: var(--brand-primary);
}

.index {
  font-size: var(--fs-body-sm);
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: var(--space-2);
}

.title {
  display: block;
  font-size: var(--fs-body);
  font-weight: 500;
  color: var(--text-link);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 100%;
}

.title:hover {
  text-decoration: underline;
}

.meta {
  font-size: var(--fs-body-sm);
  color: var(--text-disabled);
  margin-top: 4px;
}

.summary {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.5;
  margin: var(--space-2) 0 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.read-more {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  font-size: var(--fs-body-sm);
  color: var(--text-link);
  margin-top: var(--space-2);
}

.read-more:hover {
  text-decoration: underline;
}
</style>
