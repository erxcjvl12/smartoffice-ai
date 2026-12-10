<script setup lang="ts">
defineProps<{
  lines?: number
  width?: number | number[]
  height?: number
  rounded?: boolean
}>()
</script>

<template>
  <div class="skeleton-wrap">
    <div
      v-for="n in (Array.isArray(lines) ? lines : typeof lines === 'number' ? lines : 3)"
      :key="n"
      class="bar"
      :style="{
        width: Array.isArray(width) ? (width[n-1] ? width[n-1] + '%' : '100%') : (typeof width === 'number' ? width + '%' : '100%'),
        height: (height || 12) + 'px',
        borderRadius: rounded ? '9999px' : '4px',
      }"
    ></div>
  </div>
</template>

<style scoped>
.skeleton-wrap {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.bar {
  background: var(--bg-hover);
  animation: pulse 1.5s ease-in-out infinite;
}
</style>
