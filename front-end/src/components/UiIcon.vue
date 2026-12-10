<script setup lang="ts">
/**
 * UiIcon — 统一图标组件
 * 优先使用 Material Symbols Outlined（通过 name 映射）
 * 部分保留历史 SVG（向后兼容）
 */
defineProps<{ name: string; size?: number; filled?: boolean; className?: string }>()
</script>

<template>
  <span
    class="ui-icon material-symbols-outlined"
    :class="[{ filled }, className]"
    :style="{ fontSize: `${(size ?? 20)}px` }"
    aria-hidden="true"
  >{{ name }}</span>
</template>

<style scoped>
.ui-icon {
  width: 1em;
  height: 1em;
  display: inline-grid;
  place-items: center;
  line-height: 1;
  flex: none;
  user-select: none;
}
</style>
