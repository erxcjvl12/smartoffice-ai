<script setup lang="ts">
import { onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import ToastContainer from './components/ToastContainer.vue'
import { useUiStore } from './stores/ui'

const ui = useUiStore()
const route = useRoute()

// 路由切换时关闭所有弹窗
watch(
  () => route.fullPath,
  () => {
    ui.closeAllModals()
  }
)

onMounted(() => {
  ui.initTheme()
})
</script>

<template>
  <router-view v-slot="{ Component }">
    <transition name="page" mode="out-in">
      <component :is="Component" />
    </transition>
  </router-view>
  <ToastContainer />
</template>

<style>
.page-enter-active,
.page-leave-active {
  transition: opacity var(--dur-base) var(--ease-out);
}
.page-enter-from,
.page-leave-to {
  opacity: 0;
}
</style>
