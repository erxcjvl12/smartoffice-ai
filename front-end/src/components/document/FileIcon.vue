<script setup lang="ts">
import type { DocumentItem } from '../../stores/document'
import type { PropType } from 'vue'

const props = defineProps({
  type: {
    type: String as PropType<DocumentItem['type']>,
    required: true,
  },
  size: { type: Number, default: 24 },
})

const TYPE_MAP: Record<string, { icon: string; color: string; bg: string }> = {
  pdf: { icon: 'picture_as_pdf', color: '#EF4444', bg: 'rgba(239, 68, 68, 0.12)' },
  doc: { icon: 'description', color: '#3B82F6', bg: 'rgba(59, 130, 246, 0.12)' },
  xls: { icon: 'table_chart', color: '#22C55E', bg: 'rgba(34, 197, 94, 0.12)' },
  ppt: { icon: 'slideshow', color: '#F59E0B', bg: 'rgba(245, 158, 11, 0.12)' },
  txt: { icon: 'article', color: '#6B6B80', bg: 'rgba(107, 107, 128, 0.12)' },
  image: { icon: 'image', color: '#8B5CF6', bg: 'rgba(139, 92, 246, 0.12)' },
}

const meta = TYPE_MAP[props.type] || TYPE_MAP.txt
</script>

<template>
  <span
    class="file-icon material-symbols-outlined"
    :style="{
      fontSize: size + 'px',
      color: meta.color,
      background: meta.bg,
    }"
  >{{ meta.icon }}</span>
</template>

<style scoped>
.file-icon {
  width: 1.4em;
  height: 1.4em;
  display: inline-grid;
  place-items: center;
  border-radius: var(--radius-md);
  padding: 0.2em;
  font-variation-settings: 'FILL' 0, 'wght' 400;
  flex: none;
  line-height: 1;
}
</style>
