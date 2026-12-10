<script setup lang="ts">
import { useRouter } from 'vue-router'
import UiIcon from '../components/UiIcon.vue'

const router = useRouter()
</script>

<template>
  <div class="not-found">
    <h1>404</h1>
    <p>页面走丢了，去别处看看吧。</p>
    <button class="back" @click="router.push('/')">
      <UiIcon name="home" :size="18" />返回首页
    </button>
  </div>
</template>

<style scoped>
.not-found {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--space-3);
  background: var(--bg-page);
  color: var(--text-primary);
}

.not-found h1 {
  font-size: 96px;
  font-weight: 700;
  background: var(--brand-gradient);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}

.not-found p {
  color: var(--text-secondary);
  font-size: var(--fs-body);
}

.back {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  padding: 10px var(--space-5);
  background: var(--brand-gradient);
  color: #FFFFFF;
  border-radius: var(--radius-lg);
  font-size: var(--fs-body);
  margin-top: var(--space-3);
}
</style>
